# -*- coding: utf-8 -*-
"""
abaAcademy.arabic_lab.rhymes
============================

معجم القوافي — words that end the same way, for poets and for teaching the
rhyme letter (الرويّ): give a word or an ending and get the vowelled words
of the Arramooz dictionary (the one the morphology lab uses) that share its
last letters, grouped by pattern, with how many there are. Built on the
word list already in the academy.
"""

from __future__ import annotations

import re
from collections import defaultdict
from typing import Dict, List

HARAKAT = re.compile("[ً-ْٰـ]")


def _plain(w: str) -> str:
    w = HARAKAT.sub("", w)
    return re.sub("[أإآ]", "ا", w)


_index: Dict[str, List[str]] = {}


def _words() -> List[dict]:
    from .sarf import Sarf
    return Sarf.get().words


def find(text: str, length: int = 0, limit: int = 300) -> List[str]:
    """Words ending like text. length: how many final letters must match
    (0 = the last two: the rhyme letter and the one before it)."""
    t = _plain(text.strip())
    if not t:
        raise ValueError("اكتب كلمة أو نهاية كلمة.")
    if " " in t:
        raise ValueError("اكتب كلمة واحدة.")
    n = length or min(2, len(t))
    end = t[-n:]
    seen, out = set(), []
    for w in _words():
        u = _plain(w["u"])
        if u.endswith(end) and u != t and u not in seen:
            seen.add(u)
            out.append(w["w"])
    out.sort(key=lambda x: (len(_plain(x)), x))
    return out[:limit]


def count_by_rawi() -> List[str]:
    """How many dictionary words end in each letter: a hint at which rhyme
    letters are easy (ر، ل، م، ن، د، ب) and which are rare."""
    c: Dict[str, int] = defaultdict(int)
    for w in _words():
        u = _plain(w["u"])
        last = u[-1] if u and u[-1] not in "ةهاىي" else (u[-2] if len(u) > 1 and u[-1] in "ةه" else u[-1:])
        if last:
            c[last] += 1
    return [f"{k}: {v} كلمة" for k, v in sorted(c.items(), key=lambda x: -x[1])]
