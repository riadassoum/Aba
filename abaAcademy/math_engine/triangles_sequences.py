# -*- coding: utf-8 -*-
"""
abaAcademy.math_engine.triangles_sequences
==========================================

حلّ المثلثات والمتتاليات — solving any triangle from three of its parts
(three sides; two sides and the included angle; two angles and a side; and
the ambiguous case of two sides and a non-included angle, which can have
two answers) with the law of sines, the law of cosines and Heron's
formula; and arithmetic and geometric sequences: the n-th term, the sum of
the first n terms, the sum to infinity, and recognising a sequence from its
first terms.
"""

from __future__ import annotations

import math
from typing import List, Optional, Sequence, Tuple


def _f(x: float) -> str:
    return str(int(round(x))) if abs(x - round(x)) < 1e-9 else f"{x:.4f}".rstrip("0").rstrip(".")


def _rad(d):
    return math.radians(d)


def _deg(r):
    return math.degrees(r)


def _describe(a, b, c, A, B, C) -> List[str]:
    s = (a + b + c) / 2
    area = math.sqrt(max(0.0, s * (s - a) * (s - b) * (s - c)))
    kinds = []
    sides = sorted([a, b, c])
    if abs(a - b) < 1e-9 and abs(b - c) < 1e-9:
        kinds.append("متطابق الأضلاع")
    elif abs(a - b) < 1e-9 or abs(b - c) < 1e-9 or abs(a - c) < 1e-9:
        kinds.append("متطابق الضلعين")
    else:
        kinds.append("مختلف الأضلاع")
    big = max(A, B, C)
    kinds.append("قائم الزاوية" if abs(big - 90) < 1e-6 else ("منفرج الزاوية" if big > 90 else "حادّ الزوايا"))
    return [f"الأضلاع: أ = {_f(a)}، ب = {_f(b)}، ج = {_f(c)}.",
            f"الزوايا: الزاوية المقابلة لـ أ = {_f(A)}°، والمقابلة لـ ب = {_f(B)}°، والمقابلة لـ ج = {_f(C)}°.",
            f"المساحة بقانون هيرون = {_f(area)}، والمحيط = {_f(a + b + c)}.",
            f"المثلث {' و'.join(kinds)}.", ]


MODES = ["ثلاثة أضلاع (أ، ب، ج)", "ضلعان والزاوية بينهما (أ، ب، الزاوية ج)",
         "زاويتان والضلع بينهما (الزاوية أ، الزاوية ب، الضلع ج)", "زاويتان وضلع مقابل لإحداهما (الزاوية أ، الزاوية ب، الضلع أ)",
         "ضلعان وزاوية مقابلة لأحدهما (أ، ب، الزاوية أ)"]


def solve_triangle(mode: int, v: Sequence[float]) -> List[str]:
    if len(v) < 3:
        raise ValueError("اكتب ثلاث قيم مفصولة بفواصل.")
    x, y, z = v[:3]
    if mode == 0:
        a, b, c = x, y, z
        if min(a, b, c) <= 0 or a + b <= c or a + c <= b or b + c <= a:
            raise ValueError("هذه الأطوال لا تصنع مثلثًا: مجموع أيّ ضلعين يجب أن يزيد على الثالث.")
        A = _deg(math.acos((b * b + c * c - a * a) / (2 * b * c)))
        B = _deg(math.acos((a * a + c * c - b * b) / (2 * a * c)))
        return ["بقانون جيب التمام: جتا الزاوية = (مجموع مربّعي الضلعين المجاورين − مربّع المقابل) ÷ (2 × حاصل ضربهما)."] + \
            _describe(a, b, c, A, B, 180 - A - B)
    if mode == 1:
        a, b, C = x, y, z
        if a <= 0 or b <= 0 or not 0 < C < 180:
            raise ValueError("الضلعان موجبان والزاوية بين 0 و180.")
        c = math.sqrt(a * a + b * b - 2 * a * b * math.cos(_rad(C)))
        A = _deg(math.acos(max(-1, min(1, (b * b + c * c - a * a) / (2 * b * c)))))
        return [f"بقانون جيب التمام: ج² = أ² + ب² − 2 أ ب جتا ج، فـ ج = {_f(c)}."] + _describe(a, b, c, A, 180 - A - C, C)
    if mode in (2, 3):
        A, B, s = x, y, z
        if A <= 0 or B <= 0 or A + B >= 180 or s <= 0:
            raise ValueError("مجموع الزاويتين أقلّ من 180 والضلع موجب.")
        C = 180 - A - B
        k = s / math.sin(_rad(C if mode == 2 else A))
        a, b, c = k * math.sin(_rad(A)), k * math.sin(_rad(B)), k * math.sin(_rad(C))
        return [f"الزاوية الثالثة = 180 − {_f(A)} − {_f(B)} = {_f(C)}°.",
                f"بقانون الجيوب: كل ضلع ÷ جيب الزاوية المقابلة = {_f(k)}."] + _describe(a, b, c, A, B, C)
    a, b, A = x, y, z
    if a <= 0 or b <= 0 or not 0 < A < 180:
        raise ValueError("الضلعان موجبان والزاوية بين 0 و180.")
    sinB = b * math.sin(_rad(A)) / a
    if sinB > 1 + 1e-12:
        return ["بقانون الجيوب جيب الزاوية ب أكبر من واحد، فلا مثلث بهذه القياسات."]
    sinB = min(1.0, sinB)
    out = [f"بقانون الجيوب: جا ب = ب × جا أ ÷ أ = {_f(sinB)}. هذه الحالة الملتبسة قد يكون لها حلّان."]
    sols = []
    for B in {round(_deg(math.asin(sinB)), 9), round(180 - _deg(math.asin(sinB)), 9)}:
        if A + B < 180 - 1e-9:
            sols.append(B)
    for n, B in enumerate(sorted(sols), 1):
        C = 180 - A - B
        c = a * math.sin(_rad(C)) / math.sin(_rad(A))
        out.append(f"الحلّ {n}:")
        out += _describe(a, b, c, A, B, C)
    if not sols:
        out.append("لا مثلث بهذه القياسات.")
    return out


# -- sequences ------------------------------------------------------------------

def identify(terms: Sequence[float]) -> Tuple[str, float, float]:
    """('arith', a1, d) or ('geom', a1, r) or ('none', 0, 0)."""
    if len(terms) < 3:
        raise ValueError("اكتب ثلاثة حدود على الأقلّ.")
    d = [terms[i + 1] - terms[i] for i in range(len(terms) - 1)]
    if all(abs(x - d[0]) < 1e-9 for x in d):
        return "arith", terms[0], d[0]
    if all(t != 0 for t in terms):
        r = [terms[i + 1] / terms[i] for i in range(len(terms) - 1)]
        if all(abs(x - r[0]) < 1e-9 for x in r):
            return "geom", terms[0], r[0]
    return "none", 0.0, 0.0


def describe_sequence(terms: Sequence[float], n: Optional[int] = None) -> List[str]:
    kind, a, k = identify(terms)
    if kind == "none":
        diffs = [terms[i + 1] - terms[i] for i in range(len(terms) - 1)]
        sec = [diffs[i + 1] - diffs[i] for i in range(len(diffs) - 1)]
        if len(sec) >= 2 and all(abs(x - sec[0]) < 1e-9 for x in sec):
            return [f"ليست حسابية ولا هندسية، لكن الفروق الثانية ثابتة ({_f(sec[0])}) فهي تربيعية."]
        return ["ليست حسابية ولا هندسية بحسب هذه الحدود."]
    n = n or len(terms) + 1
    if kind == "arith":
        an = a + (n - 1) * k
        sn = n / 2 * (2 * a + (n - 1) * k)
        return [f"متتالية حسابية حدّها الأوّل {_f(a)} وأساسها (الفرق) {_f(k)}.",
                f"الحدّ النوني: حـ ن = {_f(a)} + (ن − 1) × {_f(k)}، فالحدّ رقم {n} = {_f(an)}.",
                f"مجموع أوّل {n} حدًّا = ن ÷ 2 × (2 × الأوّل + (ن − 1) × الأساس) = {_f(sn)}."]
    an = a * k ** (n - 1)
    sn = a * n if k == 1 else a * (1 - k ** n) / (1 - k)
    out = [f"متتالية هندسية حدّها الأوّل {_f(a)} وأساسها (النسبة) {_f(k)}.",
           f"الحدّ النوني: حـ ن = {_f(a)} × {_f(k)} أس (ن − 1)، فالحدّ رقم {n} = {_f(an)}.",
           f"مجموع أوّل {n} حدًّا = الأوّل × (1 − النسبة أس ن) ÷ (1 − النسبة) = {_f(sn)}."]
    out.append(f"ولأن القيمة المطلقة للنسبة أقلّ من واحد فمجموعها إلى ما لا نهاية = الأوّل ÷ (1 − النسبة) = "
               f"{_f(a / (1 - k))}." if abs(k) < 1 else "ومجموعها إلى ما لا نهاية غير منتهٍ لأن النسبة ليست أقلّ من واحد.")
    return out
