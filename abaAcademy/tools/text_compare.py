# -*- coding: utf-8 -*-
"""
abaAcademy.tools.text_compare
=============================

مصحّح الإملاء والمقارنة — compares a pupil's text with the original word by
word, the way a teacher marks a dictation: words left out, words added,
words misspelt (with the letters that differ named), and a score. It can
ignore harakat, hamza shapes, taa marbuta and alif maqsura, and punctuation,
so the teacher decides what counts as a mistake. Also useful for checking a
memorised passage against its text.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field
from typing import List

HARAKAT = re.compile("[ً-ْٰـ]")
PUNCT = re.compile(r"[\.,،؛;:!؟?\"'()\[\]\u00ab\u00bb\-–—…]")
HAMZA = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا"})
TAA = str.maketrans({"ة": "ه", "ى": "ي"})


@dataclass
class Options:
    ignore_harakat: bool = True
    ignore_hamza: bool = False
    ignore_taa_alif: bool = False
    ignore_punct: bool = True


@dataclass
class Report:
    total: int
    correct: int
    items: List[str] = field(default_factory=list)

    @property
    def score(self) -> int:
        return round(100 * self.correct / self.total) if self.total else 100

    def summary(self) -> str:
        wrong = self.total - self.correct
        return (f"الدرجة {self.score} من 100: {self.correct} كلمة صحيحة من {self.total}، "
                f"و{wrong} {'خطأ' if wrong == 1 else 'أخطاء'}.")


def _norm(w: str, o: Options) -> str:
    if o.ignore_punct:
        w = PUNCT.sub("", w)
    if o.ignore_harakat:
        w = HARAKAT.sub("", w)
    if o.ignore_hamza:
        w = w.translate(HAMZA)
    if o.ignore_taa_alif:
        w = w.translate(TAA)
    return w.lower()


def _letters(a: str, b: str) -> str:
    sm = difflib.SequenceMatcher(None, a, b)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "replace":
            out.append(f"{a[i1:i2]} صارت {b[j1:j2]}")
        elif tag == "delete":
            out.append(f"سقط {a[i1:i2]}")
        elif tag == "insert":
            out.append(f"زيد {b[j1:j2]}")
    return "، ".join(out)


def compare(original: str, pupil: str, opts: Options = None) -> Report:
    o = opts or Options()
    a = [w for w in original.split() if _norm(w, o)]
    b = [w for w in pupil.split() if _norm(w, o)]
    na, nb = [_norm(w, o) for w in a], [_norm(w, o) for w in b]
    sm = difflib.SequenceMatcher(None, na, nb, autojunk=False)
    rep = Report(len(a), 0)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            rep.correct += i2 - i1
        elif tag == "replace":
            pairs = list(zip(range(i1, i2), range(j1, j2)))
            for i, j in pairs:
                rep.items.append(f"الكلمة {i + 1}: كُتبت {b[j]} والصواب {a[i]} ({_letters(na[i], nb[j])}).")
            for i in range(i1 + len(pairs), i2):
                rep.items.append(f"الكلمة {i + 1}: سقطت {a[i]}.")
            for j in range(j1 + len(pairs), j2):
                rep.items.append(f"بعد الكلمة {i2}: زيدت {b[j]}.")
        elif tag == "delete":
            for i in range(i1, i2):
                rep.items.append(f"الكلمة {i + 1}: سقطت {a[i]}.")
        elif tag == "insert":
            for j in range(j1, j2):
                rep.items.append(f"بعد الكلمة {i1}: زيدت {b[j]}.")
    return rep
