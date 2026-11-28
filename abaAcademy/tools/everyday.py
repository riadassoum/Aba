# -*- coding: utf-8 -*-
"""
abaAcademy.tools.everyday
=========================

حاسبة النسب والحياة اليومية — the percentages and money sums of daily
life, each with its steps: a percentage of a number, what percent one
number is of another, percentage increase or decrease, a discount and the
price after it, adding or removing VAT, sharing a bill with a tip, which
pack is cheaper per unit, the average speed and time of a trip, and fuel
use. Plus the password tools of the programming course: a generator using
the operating system's secure randomness and a strength check.
"""

from __future__ import annotations

import math
import secrets
import string
from typing import List, Tuple


def _f(x: float) -> str:
    return f"{round(x, 2):g}"


CALCS = ["كم يساوي س٪ من عدد (النسبة، العدد)", "كم نسبة عدد من آخر (الجزء، الكلّ)",
         "نسبة التغيّر (القديم، الجديد)", "الخصم (السعر، نسبة الخصم)", "إضافة الضريبة (السعر، النسبة)",
         "استخراج الضريبة من سعر شامل (السعر الشامل، النسبة)", "تقسيم فاتورة (المبلغ، عدد الأشخاص، نسبة الإكرامية)",
         "أيّ العبوتين أرخص (سعر الأولى، كمّيتها، سعر الثانية، كمّيتها)",
         "الرحلة (المسافة بالكيلومتر، السرعة كم/ساعة)", "استهلاك الوقود (المسافة، اللترات، سعر اللتر)"]


def calc(i: int, v: List[float]) -> List[str]:
    need = [2, 2, 2, 2, 2, 2, 3, 4, 2, 3][i]
    if len(v) < need:
        raise ValueError(f"هذا الحساب يحتاج {need} قيم مفصولة بفواصل.")
    if i == 0:
        p, n = v[:2]
        return [f"{_f(p)}٪ من {_f(n)} = {_f(n)} × {_f(p)} ÷ 100 = {_f(n * p / 100)}."]
    if i == 1:
        a, b = v[:2]
        if not b:
            raise ValueError("الكلّ لا يكون صفرًا.")
        return [f"{_f(a)} من {_f(b)} = {_f(a)} ÷ {_f(b)} × 100 = {_f(100 * a / b)}٪."]
    if i == 2:
        a, b = v[:2]
        if not a:
            raise ValueError("القيمة القديمة لا تكون صفرًا.")
        ch = 100 * (b - a) / a
        word = "زيادة" if ch > 0 else ("نقص" if ch < 0 else "لا تغيّر")
        return [f"التغيّر = (الجديد − القديم) ÷ القديم × 100 = ({_f(b)} − {_f(a)}) ÷ {_f(a)} × 100 = {_f(ch)}٪، "
                f"أي {word}."]
    if i == 3:
        p, d = v[:2]
        cut = p * d / 100
        return [f"قيمة الخصم = {_f(p)} × {_f(d)} ÷ 100 = {_f(cut)}.", f"السعر بعد الخصم = {_f(p - cut)}."]
    if i == 4:
        p, t = v[:2]
        tax = p * t / 100
        return [f"الضريبة = {_f(tax)}، والسعر الشامل = {_f(p + tax)}."]
    if i == 5:
        p, t = v[:2]
        base = p / (1 + t / 100)
        return [f"السعر قبل الضريبة = الشامل ÷ (1 + النسبة ÷ 100) = {_f(base)}، والضريبة = {_f(p - base)}."]
    if i == 6:
        total, n, tip = v[:3]
        if n < 1:
            raise ValueError("عدد الأشخاص واحد على الأقلّ.")
        t = total * tip / 100
        return [f"الإكرامية = {_f(t)}، والمجموع = {_f(total + t)}.", f"نصيب كل شخص = {_f((total + t) / n)}."]
    if i == 7:
        p1, q1, p2, q2 = v[:4]
        if not q1 or not q2:
            raise ValueError("الكمّية لا تكون صفرًا.")
        u1, u2 = p1 / q1, p2 / q2
        best = "الأولى" if u1 < u2 else ("الثانية" if u2 < u1 else "متساويتان")
        return [f"سعر الوحدة في الأولى {u1:.4g}، وفي الثانية {u2:.4g}.",
                f"الأرخص {best}" + (f"، والفرق {abs(u1 - u2) / max(u1, u2) * 100:.1f}٪ للوحدة." if best != "متساويتان"
                                    else ".")]
    if i == 8:
        d, s = v[:2]
        if s <= 0:
            raise ValueError("السرعة موجبة.")
        h = d / s
        hh, mm = int(h), round((h - int(h)) * 60)
        if mm == 60:
            hh, mm = hh + 1, 0
        return [f"الزمن = المسافة ÷ السرعة = {_f(d)} ÷ {_f(s)} = {_f(h)} ساعة، أي {hh} ساعة و{mm} دقيقة."]
    d, liters, price = v[:3]
    if not d or not liters:
        raise ValueError("المسافة واللترات لا تكون صفرًا.")
    return [f"الاستهلاك = {_f(liters * 100 / d)} لتر لكل 100 كيلومتر، أو {_f(d / liters)} كيلومتر لكل لتر.",
            f"التكلفة = {_f(liters * price)}، أي {_f(liters * price / d)} لكل كيلومتر."]


# -- passwords -----------------------------------------------------------------

SYMBOLS = "!@#$%^&*-_=+?"


def generate(length: int = 16, digits: bool = True, symbols: bool = True, upper: bool = True) -> str:
    if not 6 <= length <= 128:
        raise ValueError("الطول من 6 إلى 128.")
    pools = [string.ascii_lowercase] + ([string.ascii_uppercase] if upper else []) + \
        ([string.digits] if digits else []) + ([SYMBOLS] if symbols else [])
    alphabet = "".join(pools)
    while True:
        pw = "".join(secrets.choice(alphabet) for _ in range(length))
        if all(any(c in p for c in pw) for p in pools):
            return pw


WORDS = ("نجم قمر بحر جبل نهر شمس ورد غيم برق ريح سهل واد نخل زيت تين رمان عسل ملح خبز قلم كتاب باب نافذة سفينة "
         "طائر حصان غزال صقر نسر أسد نمر فهد ذئب دب جمل").split()


def passphrase(n: int = 5) -> str:
    """Arabic words chosen with secure randomness, joined by hyphens."""
    return "-".join(secrets.choice(WORDS) for _ in range(max(3, min(n, 12))))


COMMON = {"123456", "password", "123456789", "12345678", "qwerty", "111111", "abc123", "password1", "000000",
          "iloveyou", "admin", "welcome", "123123", "qwerty123", "1q2w3e4r", "letmein", "football"}


def strength(pw: str) -> Tuple[int, List[str]]:
    """Entropy-based strength in bits with plain advice."""
    if not pw:
        raise ValueError("اكتب كلمة مرور.")
    pool = 0
    if any(c.islower() and c.isascii() for c in pw):
        pool += 26
    if any(c.isupper() for c in pw):
        pool += 26
    if any(c.isdigit() for c in pw):
        pool += 10
    if any(not c.isalnum() and c.isascii() for c in pw):
        pool += 32
    if any(not c.isascii() for c in pw):
        pool += 40
    bits = int(len(pw) * math.log2(pool or 1))
    tips = []
    if pw.lower() in COMMON:
        return 0, ["هذه من أشهر كلمات المرور في العالم، وتُكسر في أقلّ من ثانية."]
    if len(set(pw)) <= 2:
        bits = min(bits, 10)
        tips.append("الحروف مكرّرة.")
    if len(pw) < 12:
        tips.append("اجعلها 12 حرفًا أو أكثر.")
    if pool < 60:
        tips.append("امزج الحروف الصغيرة والكبيرة والأرقام والرموز، أو استعمل عبارة من كلمات كثيرة.")
    level = ("ضعيفة جدًّا" if bits < 28 else "ضعيفة" if bits < 36 else "متوسّطة" if bits < 60 else "قويّة" if bits < 80
             else "قويّة جدًّا")
    return bits, [f"القوّة {level}، نحو {bits} بت من العشوائية."] + tips
