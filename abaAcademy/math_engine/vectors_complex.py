# -*- coding: utf-8 -*-
"""
abaAcademy.math_engine.vectors_complex
======================================

المتّجهات والأعداد المركّبة — vectors in two and three dimensions (length,
sum, difference, scalar multiple, dot and cross products, the angle between
two vectors, projection, unit vector, the area of the parallelogram and the
volume of the box they span) and complex numbers (the four operations,
modulus and argument, conjugate, polar and exponential forms, powers by de
Moivre and the n-th roots). Every answer comes with its law.
"""

from __future__ import annotations

import cmath
import math
import re
from typing import List, Sequence, Tuple

DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩٫،", "0123456789.,")


def _f(x: float) -> str:
    if abs(x - round(x)) < 1e-9:
        return str(int(round(x)))
    return f"{x:.6g}"


def parse_vector(text: str) -> List[float]:
    t = text.translate(DIGITS).replace("(", " ").replace(")", " ").replace("<", " ").replace(">", " ")
    parts = [p for p in re.split(r"[,\s;]+", t) if p]
    try:
        v = [float(p) for p in parts]
    except ValueError:
        raise ValueError("اكتب المتّجه أعدادًا مفصولة بفواصل، مثل 3، 4 أو 1، 2، 3.")
    if len(v) not in (2, 3):
        raise ValueError("المتّجه بعدان أو ثلاثة أبعاد.")
    return v


def vec(v: Sequence[float]) -> str:
    return "(" + "، ".join(_f(x) for x in v) + ")"


def _same(a, b):
    if len(a) != len(b):
        raise ValueError("المتّجهان يجب أن يكونا بعدد الأبعاد نفسه.")


def norm(a) -> float:
    return math.sqrt(sum(x * x for x in a))


def dot(a, b) -> float:
    _same(a, b)
    return sum(x * y for x, y in zip(a, b))


def cross(a, b) -> List[float]:
    a3 = list(a) + [0.0] * (3 - len(a))
    b3 = list(b) + [0.0] * (3 - len(b))
    return [a3[1] * b3[2] - a3[2] * b3[1], a3[2] * b3[0] - a3[0] * b3[2], a3[0] * b3[1] - a3[1] * b3[0]]


VECTOR_OPS = ["طول المتّجه الأوّل ومتّجه الوحدة", "الجمع والطرح", "الضرب القياسي (النقطي)", "الزاوية بين المتّجهين",
              "الضرب الاتّجاهي ومساحة متوازي الأضلاع", "مسقط الأوّل على الثاني", "حجم متوازي السطوح (يلزم ثالث)",
              "ضرب المتّجه الأوّل في عدد (الثاني عدد واحد)"]


def vector_op(i: int, a: List[float], b: List[float], c: List[float] = None) -> List[str]:
    if i == 0:
        n = norm(a)
        lines = [f"الطول = جذر مجموع مربّعات المركّبات = جذر {_f(sum(x * x for x in a))} = {_f(n)}."]
        if n:
            lines.append(f"متّجه الوحدة = المتّجه ÷ طوله = {vec([x / n for x in a])}.")
        return lines
    if i == 7:
        k = b[0]
        return [f"{_f(k)} × {vec(a)} = {vec([k * x for x in a])}، بضرب كل مركّبة في العدد."]
    if i == 1:
        _same(a, b)
        return [f"المجموع = {vec([x + y for x, y in zip(a, b)])}، بجمع المركّبات المتناظرة.",
                f"الفرق (الأوّل ناقص الثاني) = {vec([x - y for x, y in zip(a, b)])}."]
    if i == 2:
        d = dot(a, b)
        terms = " + ".join(f"{_f(x)}×{_f(y)}" for x, y in zip(a, b))
        return [f"الضرب القياسي = {terms} = {_f(d)}.",
                "المتّجهان متعامدان لأن ضربهما القياسي صفر." if abs(d) < 1e-12 else
                ("الزاوية بينهما حادّة." if d > 0 else "الزاوية بينهما منفرجة.")]
    if i == 3:
        na, nb = norm(a), norm(b)
        if not na or not nb:
            raise ValueError("لا زاوية مع المتّجه الصفري.")
        c_ = max(-1.0, min(1.0, dot(a, b) / (na * nb)))
        ang = math.degrees(math.acos(c_))
        return [f"جتا الزاوية = الضرب القياسي ÷ (الطول × الطول) = {_f(dot(a, b))} ÷ ({_f(na)} × {_f(nb)}) = {_f(c_)}.",
                f"الزاوية = {_f(ang)} درجة."]
    if i == 4:
        cr = cross(a, b)
        return [f"الضرب الاتّجاهي = {vec(cr)}، وهو عمودي على المتّجهين كليهما.",
                f"طوله = مساحة متوازي الأضلاع المنشأ عليهما = {_f(norm(cr))}، ومساحة المثلث نصفها {_f(norm(cr) / 2)}."]
    if i == 5:
        nb2 = dot(b, b)
        if not nb2:
            raise ValueError("لا مسقط على المتّجه الصفري.")
        k = dot(a, b) / nb2
        return [f"المسقط = (الضرب القياسي ÷ مربّع طول الثاني) × الثاني = {_f(k)} × {vec(b)} = {vec([k * x for x in b])}.",
                f"طول المسقط القياسي = {_f(dot(a, b) / math.sqrt(nb2))}."]
    if i == 6:
        if not c or len(a) != 3 or len(b) != 3 or len(c) != 3:
            raise ValueError("حجم متوازي السطوح يحتاج ثلاثة متّجهات ثلاثية الأبعاد.")
        v = dot(a, cross(b, c))
        return [f"الضرب الثلاثي القياسي = الأوّل · (الثاني × الثالث) = {_f(v)}.",
                f"الحجم = القيمة المطلقة = {_f(abs(v))}" + ("، والمتّجهات في مستوى واحد." if abs(v) < 1e-12 else ".")]
    raise ValueError(i)


# -- complex numbers ---------------------------------------------------------

def parse_complex(text: str) -> complex:
    t = text.translate(DIGITS).replace(" ", "").replace("ت", "j").replace("i", "j").replace("−", "-")
    if not t:
        raise ValueError("اكتب عددًا مركّبًا مثل 3+4i.")
    t = re.sub(r"(?<![\d.])j", "1j", t)
    if not re.fullmatch(r"[0-9.+\-j]+", t):
        raise ValueError("اكتب العدد المركّب بالصيغة أ+بi، مثل 3+4i أو 2-i.")
    try:
        return complex(t)
    except ValueError:
        raise ValueError("اكتب العدد المركّب بالصيغة أ+بi، مثل 3+4i أو 2-i.")


def cstr(z: complex) -> str:
    a, b = z.real, z.imag
    if abs(b) < 1e-12:
        return _f(a)
    if abs(a) < 1e-12:
        return f"{_f(b)}i"
    return f"{_f(a)} {'+' if b > 0 else '−'} {_f(abs(b))}i"


def spoken_c(z: complex) -> str:
    a, b = z.real, z.imag
    if abs(b) < 1e-12:
        return _f(a)
    im = f"{_f(abs(b))} i"
    if abs(a) < 1e-12:
        return ("سالب " if b < 0 else "") + im
    return f"{_f(a)} {'زائد' if b > 0 else 'ناقص'} {im}"


COMPLEX_OPS = ["الجمع والطرح", "الضرب", "القسمة", "المقياس والسعة والمرافق", "الصيغة القطبية والأسّية",
               "الرفع لقوّة (الثاني عدد صحيح)", "الجذور النونية للأوّل (الثاني ن)"]


def complex_op(i: int, z: complex, w: complex) -> List[str]:
    if i == 0:
        return [f"المجموع = {cstr(z + w)}، بجمع الحقيقي مع الحقيقي والتخيّلي مع التخيّلي.",
                f"الفرق = {cstr(z - w)}."]
    if i == 1:
        return [f"({cstr(z)})({cstr(w)}) = {cstr(z * w)}، بفكّ الأقواس و i² = −1."]
    if i == 2:
        if w == 0:
            raise ValueError("لا قسمة على صفر.")
        return [f"نضرب البسط والمقام في مرافق المقام {cstr(w.conjugate())}.",
                f"الناتج = {cstr(z / w)}."]
    if i == 3:
        r, th = abs(z), cmath.phase(z)
        return [f"المقياس = جذر (الحقيقي² + التخيّلي²) = {_f(r)}.",
                f"السعة = {_f(math.degrees(th))} درجة ({_f(th)} راديان).", f"المرافق = {cstr(z.conjugate())}."]
    if i == 4:
        r, th = abs(z), cmath.phase(z)
        return [f"الصيغة القطبية: {_f(r)} (جتا {_f(math.degrees(th))}° + i جا {_f(math.degrees(th))}°).",
                f"الصيغة الأسّية: {_f(r)} هـ^(i × {_f(th)})."]
    if i == 5:
        n = int(round(w.real))
        r, th = abs(z), cmath.phase(z)
        res = z ** n
        return [f"بنظرية دي موافر: المقياس أس {n} = {_f(r ** n)}، والسعة × {n} = {_f(math.degrees(th * n))} درجة.",
                f"الناتج = {cstr(complex(round(res.real, 9), round(res.imag, 9)))}."]
    if i == 6:
        n = int(round(w.real))
        if n < 1:
            raise ValueError("ن عدد صحيح موجب.")
        r, th = abs(z), cmath.phase(z)
        roots = [cmath.rect(r ** (1 / n), (th + 2 * math.pi * k) / n) for k in range(n)]
        return [f"له {n} {'جذر' if n == 1 else 'جذران' if n == 2 else 'جذور'}، مقياس كلٍّ منها الجذر النوني للمقياس = {_f(r ** (1 / n))}، وتتوزّع بالتساوي "
                "على دائرة."] + [f"الجذر {k + 1}: {cstr(complex(round(q.real, 9), round(q.imag, 9)))}"
                                 for k, q in enumerate(roots)]
    raise ValueError(i)
