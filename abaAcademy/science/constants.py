# -*- coding: utf-8 -*-
"""
abaAcademy.science.constants
============================

الثوابت الفيزيائية والبادئات — the constants of physics and chemistry with
their CODATA 2018 values (the seven defining constants of the SI are exact
since 2019), their symbols and units, and the SI prefixes from quecto to
quetta, with a converter between prefixes and a quiz.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from typing import List, Optional, Tuple


@dataclass
class Constant:
    name: str
    symbol: str
    value: float
    unit: str
    exact: bool
    note: str = ""

    def text(self) -> str:
        v = f"{self.value:.10g}".replace("e", " × 10^")
        return (f"{self.name} ({self.symbol}) = {v} {self.unit}" + ("، قيمة مضبوطة بالتعريف" if self.exact else "")
                + (f". {self.note}" if self.note else "."))


CONSTANTS = [
    Constant("سرعة الضوء في الفراغ", "c", 299792458, "متر/ثانية", True),
    Constant("ثابت بلانك", "h", 6.62607015e-34, "جول·ثانية", True),
    Constant("الشحنة الأوّلية", "e", 1.602176634e-19, "كولوم", True, "شحنة البروتون، والإلكترون سالبها"),
    Constant("ثابت بولتزمان", "k", 1.380649e-23, "جول/كلفن", True),
    Constant("عدد أفوغادرو", "Nₐ", 6.02214076e23, "لكل مول", True),
    Constant("تردّد انتقال السيزيوم", "Δν", 9192631770, "هرتز", True, "به تُعرَّف الثانية"),
    Constant("الكفاءة الضوئية", "Kcd", 683, "لومن/واط", True),
    Constant("ثابت الغازات العام", "R", 8.314462618, "جول/(مول·كلفن)", True, "حاصل ضرب أفوغادرو في بولتزمان"),
    Constant("ثابت فاراداي", "F", 96485.33212, "كولوم/مول", True, "حاصل ضرب أفوغادرو في الشحنة الأوّلية"),
    Constant("ثابت الجاذبية العام", "G", 6.67430e-11, "نيوتن·متر²/كغ²", False),
    Constant("تسارع الجاذبية المعياري", "g", 9.80665, "متر/ثانية²", True, "قيمة اصطلاحية؛ تختلف قليلًا من مكان لآخر"),
    Constant("كتلة الإلكترون", "mₑ", 9.1093837015e-31, "كغ", False),
    Constant("كتلة البروتون", "mₚ", 1.67262192369e-27, "كغ", False),
    Constant("كتلة النيوترون", "mₙ", 1.67492749804e-27, "كغ", False),
    Constant("وحدة الكتل الذرّية", "u", 1.66053906660e-27, "كغ", False),
    Constant("سماحية الفراغ الكهربائية", "ε₀", 8.8541878128e-12, "فاراد/متر", False),
    Constant("نفاذية الفراغ المغناطيسية", "μ₀", 1.25663706212e-6, "نيوتن/أمبير²", False),
    Constant("ثابت كولوم", "kₑ", 8.9875517923e9, "نيوتن·متر²/كولوم²", False),
    Constant("ثابت ستيفان بولتزمان", "σ", 5.670374419e-8, "واط/(متر²·كلفن⁴)", True),
    Constant("ثابت ريدبيرغ", "R∞", 10973731.568160, "لكل متر", False),
    Constant("نصف قطر بور", "a₀", 5.29177210903e-11, "متر", False),
    Constant("ثابت البنية الدقيقة", "α", 7.2973525693e-3, "بلا وحدة", False, "نحو 1 على 137"),
    Constant("الإلكترون فولت", "eV", 1.602176634e-19, "جول", True),
    Constant("الضغط الجوّي المعياري", "atm", 101325, "باسكال", True),
    Constant("الحجم المولي للغاز المثالي عند 0°س و1 ضغط جوّي", "Vm", 22.41396954, "لتر/مول", True),
    Constant("ثابت فين للإزاحة", "b", 2.897771955e-3, "متر·كلفن", True),
    Constant("الصفر المطلق", "0 K", -273.15, "درجة مئوية", True),
]

PREFIXES: List[Tuple[str, str, str, int]] = [
    ("كويتا", "quetta", "Q", 30), ("رونا", "ronna", "R", 27), ("يوتا", "yotta", "Y", 24), ("زيتا", "zetta", "Z", 21),
    ("إكسا", "exa", "E", 18), ("بيتا", "peta", "P", 15), ("تيرا", "tera", "T", 12), ("جيجا", "giga", "G", 9),
    ("ميجا", "mega", "M", 6), ("كيلو", "kilo", "k", 3), ("هكتو", "hecto", "h", 2), ("ديكا", "deca", "da", 1),
    ("ديسي", "deci", "d", -1), ("سنتي", "centi", "c", -2), ("ملّي", "milli", "m", -3), ("ميكرو", "micro", "μ", -6),
    ("نانو", "nano", "n", -9), ("بيكو", "pico", "p", -12), ("فيمتو", "femto", "f", -15), ("أتو", "atto", "a", -18),
    ("زبتو", "zepto", "z", -21), ("يوكتو", "yocto", "y", -24), ("رونتو", "ronto", "r", -27),
    ("كويكتو", "quecto", "q", -30)]


def prefix_rows() -> List[str]:
    return [f"{ar} ({en}، الرمز {sym}) = 10 أس {e}" for ar, en, sym, e in PREFIXES]


def convert_prefix(value: float, frm: int, to: int) -> Tuple[float, str]:
    """frm, to: indices into PREFIXES, or -1 for no prefix (10^0)."""
    e1 = PREFIXES[frm][3] if frm >= 0 else 0
    e2 = PREFIXES[to][3] if to >= 0 else 0
    r = value * 10 ** (e1 - e2)
    return r, f"نضرب في 10 أس ({e1} − ({e2})) = 10 أس {e1 - e2}، فالناتج {r:.10g}.".replace("e", " × 10^")


def search(q: str) -> List[Constant]:
    q = q.strip()
    return [c for c in CONSTANTS if not q or q in c.name or q.lower() == c.symbol.lower()]


@dataclass
class Question:
    prompt: str
    options: List[str]
    answer: str
    explanation: str


def make_question(rng: Optional[random.Random] = None) -> Question:
    rng = rng or random.Random()
    if rng.random() < 0.5:
        p = rng.choice(PREFIXES)
        right = f"10 أس {p[3]}"
        pool = [f"10 أس {x[3]}" for x in PREFIXES if x[3] != p[3]]
        opts = rng.sample(pool, 3) + [right]
        rng.shuffle(opts)
        return Question(f"كم تساوي البادئة {p[0]} ({p[1]})؟", opts, right, f"{p[0]} = 10 أس {p[3]}، ورمزها {p[2]}.")
    c = rng.choice(CONSTANTS)
    right = c.symbol
    opts = rng.sample([x.symbol for x in CONSTANTS if x.symbol != c.symbol], 3) + [right]
    rng.shuffle(opts)
    return Question(f"ما رمز {c.name}؟", opts, right, c.text())
