# -*- coding: utf-8 -*-
"""
abaAcademy.science.ions
=======================

الأيونات والصيغ الكيميائية — the common ions of a school chemistry course
with their charges and Arabic names, and the ionic compound any cation and
anion make: its formula by balancing the charges (the criss-cross rule
reduced to lowest terms, with brackets around polyatomic ions), its Arabic
and English names, and a quiz on charges and formulas.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from math import gcd
from typing import List, Optional, Tuple


@dataclass
class Ion:
    formula: str
    charge: int
    ar: str
    en: str
    poly: bool = False


CATIONS = [
    Ion("H", 1, "الهيدروجين", "hydrogen"), Ion("Li", 1, "الليثيوم", "lithium"), Ion("Na", 1, "الصوديوم", "sodium"),
    Ion("K", 1, "البوتاسيوم", "potassium"), Ion("Ag", 1, "الفضّة", "silver"), Ion("NH4", 1, "الأمونيوم", "ammonium", True),
    Ion("Cu", 1, "النحاس الأحادي", "copper(I)"), Ion("Mg", 2, "المغنيسيوم", "magnesium"),
    Ion("Ca", 2, "الكالسيوم", "calcium"), Ion("Ba", 2, "الباريوم", "barium"), Ion("Zn", 2, "الخارصين", "zinc"),
    Ion("Cu", 2, "النحاس الثنائي", "copper(II)"), Ion("Fe", 2, "الحديد الثنائي", "iron(II)"),
    Ion("Pb", 2, "الرصاص الثنائي", "lead(II)"), Ion("Fe", 3, "الحديد الثلاثي", "iron(III)"),
    Ion("Al", 3, "الألومنيوم", "aluminium"), Ion("Cr", 3, "الكروم الثلاثي", "chromium(III)")]
ANIONS = [
    Ion("F", -1, "الفلوريد", "fluoride"), Ion("Cl", -1, "الكلوريد", "chloride"), Ion("Br", -1, "البروميد", "bromide"),
    Ion("I", -1, "اليوديد", "iodide"), Ion("OH", -1, "الهيدروكسيد", "hydroxide", True),
    Ion("NO3", -1, "النترات", "nitrate", True), Ion("NO2", -1, "النتريت", "nitrite", True),
    Ion("HCO3", -1, "البيكربونات", "hydrogencarbonate", True), Ion("CH3COO", -1, "الأسيتات (الخلّات)", "acetate", True),
    Ion("MnO4", -1, "البرمنغنات", "permanganate", True), Ion("ClO3", -1, "الكلورات", "chlorate", True),
    Ion("O", -2, "الأكسيد", "oxide"), Ion("S", -2, "الكبريتيد", "sulfide"),
    Ion("SO4", -2, "الكبريتات", "sulfate", True), Ion("SO3", -2, "الكبريتيت", "sulfite", True),
    Ion("CO3", -2, "الكربونات", "carbonate", True), Ion("Cr2O7", -2, "الدايكرومات", "dichromate", True),
    Ion("N", -3, "النتريد", "nitride"), Ion("PO4", -3, "الفوسفات", "phosphate", True)]
SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")


def charge_text(q: int) -> str:
    n = abs(q)
    return ("+" if q > 0 else "−") if n == 1 else f"{n}{'+' if q > 0 else '−'}"


def charge_ar(q: int) -> str:
    word = {1: "أحادي", 2: "ثنائي", 3: "ثلاثي"}[abs(q)]
    return f"{'موجب' if q > 0 else 'سالب'} {word} الشحنة"


def _part(ion: Ion, n: int) -> str:
    if n == 1:
        return ion.formula
    return f"({ion.formula}){n}" if ion.poly else f"{ion.formula}{n}"


def compound(cat: Ion, an: Ion) -> Tuple[str, List[str]]:
    a, b = cat.charge, -an.charge
    g = gcd(a, b)
    nc, na = b // g, a // g
    f = _part(cat, nc) + _part(an, na)
    first = an.ar.split(" ")[0]
    name_ar = f"{first[2:] if first.startswith('ال') else first} {cat.ar}"
    steps = [f"شحنة {cat.ar} {charge_text(cat.charge)} وشحنة {an.ar} {charge_text(an.charge)}.",
             f"نحتاج {nc} من الأيون الموجب و{na} من السالب لتتعادل الشحنات: {nc} × {cat.charge} = {na} × {b}.",
             f"الصيغة: {f}، وتُكتب {f.translate(SUB)}.",
             f"الاسم: {name_ar}، وبالإنجليزية {cat.en} {an.en}."]
    return f, steps


def table() -> List[str]:
    return ([f"{i.formula}{charge_text(i.charge)}: أيون {i.ar}، {charge_ar(i.charge)}" + (" (أيون متعدّد الذرّات)" if i.poly
                                                                                           else "") for i in CATIONS] +
            [f"{i.formula}{charge_text(i.charge)}: أيون {i.ar}، {charge_ar(i.charge)}" + (" (أيون متعدّد الذرّات)" if i.poly
                                                                                           else "") for i in ANIONS])


@dataclass
class Question:
    prompt: str
    options: List[str]
    answer: str
    explanation: str


def make_question(rng: Optional[random.Random] = None) -> Question:
    rng = rng or random.Random()
    if rng.random() < 0.5:
        ion = rng.choice(CATIONS + ANIONS)
        right = charge_text(ion.charge)
        opts = ["+", "2+", "3+", "−", "2−", "3−"]
        opts = rng.sample([o for o in opts if o != right], 3) + [right]
        rng.shuffle(opts)
        return Question(f"ما شحنة أيون {ion.ar} ({ion.formula})؟", opts, right, f"{ion.formula}{right}: {charge_ar(ion.charge)}.")
    cat, an = rng.choice(CATIONS), rng.choice(ANIONS)
    right, steps = compound(cat, an)
    wrong = set()
    for nc, na in ((1, 1), (2, 1), (1, 2), (3, 2), (2, 3), (1, 3), (3, 1)):
        f = _part(cat, nc) + _part(an, na)
        if f != right:
            wrong.add(f)
    opts = rng.sample(sorted(wrong), 3) + [right]
    rng.shuffle(opts)
    return Question(f"ما صيغة المركّب من أيون {cat.ar} وأيون {an.ar}؟", opts, right, " ".join(steps))
