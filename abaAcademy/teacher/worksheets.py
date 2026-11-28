# -*- coding: utf-8 -*-
"""
abaAcademy.teacher.worksheets
=============================

مولّد أوراق العمل — for the teacher: a worksheet of exercises with its
answer key on a separate page, ready to print in large type, to emboss
(a plain text file a braille translator can take), or to read on screen.
Kinds: the four operations at three levels, fractions, missing number,
times tables, words to vowel, English numbers in words, and Arabic
spelling (a list of words read to the class as a dictation).
"""

from __future__ import annotations

import html
import random
from fractions import Fraction
from typing import List, Optional, Tuple

KINDS = ["الجمع", "الطرح", "الضرب", "القسمة", "العمليات الأربع مختلطة", "الكسور", "العدد المجهول",
         "جدول الضرب", "إملاء: كلمات من المعجم", "الأعداد بالإنجليزية"]
LEVELS = ["سهل", "متوسّط", "صعب"]


def _range(level: int) -> Tuple[int, int]:
    return [(1, 10), (10, 99), (100, 999)][level]


def make(kind: int, level: int = 0, count: int = 20, rng: Optional[random.Random] = None) -> List[Tuple[str, str]]:
    rng = rng or random.Random()
    lo, hi = _range(level)
    out: List[Tuple[str, str]] = []
    name = KINDS[kind]
    for _ in range(count):
        a, b = rng.randint(lo, hi), rng.randint(lo, hi)
        if name == "الجمع":
            out.append((f"{a} + {b} =", str(a + b)))
        elif name == "الطرح":
            a, b = max(a, b), min(a, b)
            out.append((f"{a} − {b} =", str(a - b)))
        elif name == "الضرب":
            b = rng.randint(2, 9 if level < 2 else 99)
            out.append((f"{a} × {b} =", str(a * b)))
        elif name == "القسمة":
            b = rng.randint(2, 9 if level < 2 else 25)
            out.append((f"{a * b} ÷ {b} =", str(a)))
        elif name == "العمليات الأربع مختلطة":
            out.extend(make(rng.randint(0, 3), level, 1, rng))
        elif name == "الكسور":
            d1, d2 = rng.randint(2, 9 + 3 * level), rng.randint(2, 9 + 3 * level)
            x, y = Fraction(rng.randint(1, d1 - 1), d1), Fraction(rng.randint(1, d2 - 1), d2)
            op = rng.choice("+−×")
            if op == "−" and x < y:
                x, y = y, x
            r = x + y if op == "+" else (x - y if op == "−" else x * y)
            out.append((f"{x} {op} {y} =", str(r)))
        elif name == "العدد المجهول":
            op = rng.choice("+×")
            if op == "+":
                out.append((f"{a} + ___ = {a + b}", str(b)))
            else:
                b = rng.randint(2, 9)
                out.append((f"___ × {b} = {a * b}", str(a)))
        elif name == "جدول الضرب":
            a, b = rng.randint(2, 9 + level), rng.randint(2, 10)
            out.append((f"{a} × {b} =", str(a * b)))
        elif name == "إملاء: كلمات من المعجم":
            from ..arabic_lab.sarf import Sarf
            words = [w for w in Sarf.get().words if 3 + level <= len(w["u"]) <= 4 + 2 * level]
            w = rng.choice(words)
            out.append(("اكتب الكلمة التي يمليها المعلّم: ____________", w["w"]))
        elif name == "الأعداد بالإنجليزية":
            from ..tools.num_words import en
            n = rng.randint(lo, hi * (10 if level == 2 else 1))
            out.append((f"اكتب العدد بالكلمات الإنجليزية: {n}", en(n)))
    return out[:count]


def as_text(title: str, items: List[Tuple[str, str]], with_key: bool = True) -> str:
    lines = [title, ""] + [f"{i}. {q}" for i, (q, _) in enumerate(items, 1)]
    if with_key:
        lines += ["", "\f", f"{title}: الإجابات", ""] + [f"{i}. {a}" for i, (_, a) in enumerate(items, 1)]
    return "\n".join(lines) + "\n"


def as_html(title: str, items: List[Tuple[str, str]], size_pt: int = 22, with_key: bool = True) -> str:
    t = html.escape(title)
    qs = "".join(f"<li>{html.escape(q)}</li>" for q, _ in items)
    ks = "".join(f"<li>{html.escape(a)}</li>" for _, a in items)
    key = (f'<section style="page-break-before:always"><h2>{t}: الإجابات</h2><ol>{ks}</ol></section>'
           if with_key else "")
    return (f'<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>{t}</title>'
            f'<style>body{{font-family:Arial,sans-serif;font-size:{size_pt}pt;line-height:1.9;margin:2cm}}'
            f'li{{margin-bottom:.6em}}</style></head><body><h1>{t}</h1><p>الاسم: ____________ التاريخ: ________</p>'
            f'<ol>{qs}</ol>{key}</body></html>')
