# -*- coding: utf-8 -*-
"""
abaAcademy.quran_engine.stats
=============================

إحصاءات القرآن الكريم — counts computed from the Uthmani text the academy
ships: the ayat, words and letters of each surah and of the whole Qur'an,
the longest and shortest ayat, the most frequent words, and how many times
a word occurs (with its places). The counts follow this text's spelling
and spacing, and the screen says so: the classical counts in books of
'ulum al-Qur'an differ according to how each scholar counted.
"""

from __future__ import annotations

import json
import os
import re
from collections import Counter
from functools import lru_cache
from typing import List, Tuple

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PATH = os.path.join(HERE, "resources", "quran", "quran_data.json")
MARKS = re.compile("[ً-ٰٟۖ-ۭـ]")
S, A, N, JUZ, PAGE, HQ, TEXT = range(7)


def _is_word(t: str) -> bool:
    return any("ء" <= c <= "ي" or c == "ٱ" for c in t)


def plain(word: str) -> str:
    w = MARKS.sub("", word).replace("ٱ", "ا")
    return re.sub("[أإآ]", "ا", w)


def letters(text: str) -> int:
    return sum(1 for c in text if "ء" <= c <= "ي" or c == "ٱ")


@lru_cache(maxsize=1)
def data():
    with open(PATH, encoding="utf-8") as f:
        d = json.load(f)
    words = []
    for r in d["ayat"]:
        ws = [t for t in r[TEXT].split() if _is_word(t)]
        # the basmala is printed before the first ayah of every surah but al-Fatiha (where it is ayah 1)
        # and at-Tawba; it is not part of that ayah, so it is not counted with it
        if r[A] == 1 and r[S] != 1 and [plain(w) for w in ws[:4]] == ["بسم", "الله", "الرحمن", "الرحيم"]:
            ws = ws[4:]
        words.append(ws)
    return d["ayat"], d["surahs"], words


def count(n: int, one: str, two: str, few: str, many: str = "") -> str:
    """Arabic number agreement: آية واحدة، آيتان، 3 آيات، 11 آية."""
    many = many or one
    if n == 1:
        return f"{one} واحدة" if one.endswith(("ة", "ـة")) else f"{one} واحد"
    if n == 2:
        return two
    if 3 <= n % 100 <= 10:
        return f"{n} {few}"
    return f"{n} {many}"


def surah_name(i: int) -> str:
    name = data()[1][i - 1]["name"]
    for p in ("سُورَةُ ", "سورة "):
        if name.startswith(p):
            name = name[len(p):]
    return MARKS.sub("", name).replace("\u0671", "ا")


def totals() -> List[str]:
    ayat, surahs, words = data()
    w = sum(len(x) for x in words)
    l = sum(letters(" ".join(x)) for x in words)
    mak = sum(1 for s in surahs if s["type"] == "مكية")
    return [f"في القرآن الكريم {len(surahs)} سورة، منها {mak} مكّية و{len(surahs) - mak} مدنية، و{len(ayat)} آية.",
            f"وفي هذا النصّ العثماني {w} كلمة و{l} حرفًا مكتوبًا. تختلف الأعداد المأثورة في كتب علوم القرآن "
            "باختلاف طريقة العدّ، وهذه الأعداد محسوبة من رسم هذا النصّ وتقطيع كلماته."]


def surah_stats(i: int) -> List[str]:
    ayat, surahs, words = data()
    rows = [(r, w) for r, w in zip(ayat, words) if r[S] == i]
    if not rows:
        raise ValueError("رقم السورة من 1 إلى 114.")
    wc = sum(len(w) for _, w in rows)
    lc = sum(letters(" ".join(w)) for _, w in rows)
    longest = max(rows, key=lambda x: len(x[1]))
    shortest = min(rows, key=lambda x: len(x[1]))
    s = surahs[i - 1]
    juz = sorted({r[JUZ] for r, _ in rows})
    return [f"سورة {surah_name(i)}، رقمها {i}، {s['type']}، {count(len(rows), 'آية', 'آيتان', 'آيات')}، "
            f"{count(wc, 'كلمة', 'كلمتان', 'كلمات')}، {count(lc, 'حرف', 'حرفان', 'أحرف', 'حرفًا')}.",
            f"تقع في الجزء {juz[0]}" + (f" إلى الجزء {juz[-1]}" if len(juz) > 1 else "") +
            (f"، في الصفحة {rows[0][0][PAGE]}." if rows[0][0][PAGE] == rows[-1][0][PAGE] else
             f"، من الصفحة {rows[0][0][PAGE]} إلى الصفحة {rows[-1][0][PAGE]}."),
            f"أطول آياتها الآية {longest[0][A]} في {count(len(longest[1]), 'كلمة', 'كلمتين', 'كلمات')}، "
            f"وأقصرها الآية {shortest[0][A]} في {count(len(shortest[1]), 'كلمة', 'كلمتين', 'كلمات')}."]


def ranking(by: str = "ayat", top: int = 10) -> List[str]:
    ayat, surahs, words = data()
    per = Counter()
    for r, w in zip(ayat, words):
        per[r[S]] += len(w) if by == "words" else 1
    unit = "كلمة" if by == "words" else "آية"
    longest = per.most_common(top)
    shortest = sorted(per.items(), key=lambda x: x[1])[:top]
    return ([f"أطول السور بعدد {'الكلمات' if by == 'words' else 'الآيات'}:"] +
            [f"{k + 1}. {surah_name(s)}: {n} {unit}" for k, (s, n) in enumerate(longest)] +
            ["وأقصرها:"] + [f"{k + 1}. {surah_name(s)}: {n} {unit}" for k, (s, n) in enumerate(shortest)])


def frequent(top: int = 50, skip_particles: bool = True) -> List[str]:
    _, _, words = data()
    particles = {"من", "في", "ما", "الا", "ان", "لا", "على", "الذين", "الله", "ولا", "عن", "ثم", "اذا", "قال", "او",
                 "الي", "كان", "هو", "لم", "به", "قد", "ذلك", "لهم", "كل", "يا", "انا", "الذي", "هم", "فى", "الى", "الذى",
                 "التى", "التي", "عليهم", "عليه", "منهم", "انهم", "هذا", "قالوا", "لكم", "انما", "الذين"}
    c = Counter(plain(w) for ws in words for w in ws)
    out = []
    for w, n in c.most_common():
        if skip_particles and w != "الله" and (w in particles or len(w) <= 3):
            continue
        out.append(f"{w}: {n} مرّة")
        if len(out) >= top:
            break
    return out


def occurrences(word: str, limit: int = 300) -> Tuple[int, List[str]]:
    """Exact matches of the written word (harakat and hamza shapes ignored)."""
    q = plain(word.strip())
    if not q:
        raise ValueError("اكتب كلمة.")
    ayat, _, words = data()
    places, n = [], 0
    for r, ws in zip(ayat, words):
        k = sum(1 for w in ws if plain(w) == q)
        if k:
            n += k
            if len(places) < limit:
                places.append(f"{surah_name(r[S])} {r[A]}" + (f" ({k} مرّات)" if k > 2 else " (مرّتين)" if k == 2 else ""))
    return n, places
