# -*- coding: utf-8 -*-
"""
abaAcademy.science.moon
=======================

أطوار القمر — the Moon's phase, age and illuminated fraction on any date,
and the dates and times of the coming new moons (المحاق، أي الاقتران),
first quarters, full moons and last quarters, by the algorithm in Jean
Meeus, Astronomical Algorithms (2nd ed., chapter 49), accurate to a few
minutes. The astronomical new moon is not the sighting of the crescent
that begins a Hijri month: that depends on the place and on the moon's age
and height after sunset, and the screen says so.
"""

from __future__ import annotations

import math
from datetime import datetime, timedelta, timezone
from typing import List, Tuple

SYNODIC = 29.530588861
PHASE_NAMES = ["المحاق (الاقتران)", "التربيع الأوّل", "البدر", "التربيع الأخير"]


def _jde_to_dt(jde: float) -> datetime:
    # TT is about 69 s ahead of UTC in the 2020s; good enough at minute precision
    return datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jde - 2451545.0, seconds=-69)


def _dt_to_jd(dt: datetime) -> float:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return 2451545.0 + (dt - datetime(2000, 1, 1, 12, tzinfo=timezone.utc)).total_seconds() / 86400


def phase_time(k: float) -> datetime:
    """Meeus 49.1 with the main periodic terms; k integer = new moon,
    +0.25 first quarter, +0.5 full, +0.75 last quarter."""
    T = k / 1236.85
    jde = (2451550.09766 + 29.530588861 * k + 0.00015437 * T ** 2 - 0.000000150 * T ** 3
           + 0.00000000073 * T ** 4)
    E = 1 - 0.002516 * T - 0.0000074 * T ** 2
    M = math.radians(2.5534 + 29.10535670 * k - 0.0000014 * T ** 2)
    Mp = math.radians(201.5643 + 385.81693528 * k + 0.0107582 * T ** 2 + 0.00001238 * T ** 3)
    F = math.radians(160.7108 + 390.67050284 * k - 0.0016118 * T ** 2)
    Om = math.radians(124.7746 - 1.56375588 * k + 0.0020672 * T ** 2)
    frac = round(k % 1, 2)
    if frac in (0.0, 0.5):
        if frac == 0.0:
            c = [-0.40720, 0.17241 * E, 0.01608, 0.01039, 0.00739 * E, -0.00514 * E, 0.00208 * E * E, -0.00111,
                 -0.00057, 0.00056 * E, -0.00042, 0.00042 * E, 0.00038 * E, -0.00024 * E]
        else:
            c = [-0.40614, 0.17302 * E, 0.01614, 0.01043, 0.00734 * E, -0.00515 * E, 0.00209 * E * E, -0.00111,
                 -0.00057, 0.00056 * E, -0.00042, 0.00042 * E, 0.00038 * E, -0.00024 * E]
        args = [Mp, M, 2 * Mp, 2 * F, Mp - M, Mp + M, 2 * M, Mp - 2 * F, Mp + 2 * F, 2 * Mp + M, 3 * Mp, M + 2 * F,
                M - 2 * F, 2 * Mp - M]
        jde += sum(ci * math.sin(a) for ci, a in zip(c, args))
    else:
        c = [-0.62801, 0.17172 * E, -0.01183 * E, 0.00862, 0.00804, 0.00454 * E, 0.00204 * E * E, -0.00180,
             -0.00070, -0.00040 * E, -0.00034 * E, 0.00032 * E, 0.00032 * E, -0.00028 * E * E]
        args = [Mp, M, Mp + M, 2 * Mp, 2 * F, Mp - M, 2 * M, Mp - 2 * F, Mp + 2 * F, 3 * Mp, 2 * Mp - M, M + 2 * F,
                M - 2 * F, Mp + 2 * M]
        jde += sum(ci * math.sin(a) for ci, a in zip(c, args))
        W = 0.00306 - 0.00038 * E * math.cos(M) + 0.00026 * math.cos(Mp) - 0.00002 * math.cos(Mp - M) + \
            0.00002 * math.cos(Mp + M) + 0.00002 * math.cos(2 * F)
        jde += W if frac == 0.25 else -W
    jde += 0.000325 * math.sin(Om)
    return _jde_to_dt(jde)


def _k_near(dt: datetime) -> float:
    years = (_dt_to_jd(dt) - 2451545.0) / 365.25 + 2000
    return math.floor((years - 2000) * 12.3685)


def previous_new_moon(dt: datetime) -> datetime:
    k = _k_near(dt) + 1
    while phase_time(k) > dt:
        k -= 1
    return phase_time(k)


def next_phases(dt: datetime, count: int = 8) -> List[Tuple[str, datetime]]:
    k = _k_near(dt) - 1
    out = []
    while len(out) < count:
        for q in range(4):
            t = phase_time(k + q / 4)
            if t > dt:
                out.append((PHASE_NAMES[q], t))
                if len(out) == count:
                    break
        k += 1
    return out


def state(dt: datetime) -> Tuple[float, float, str]:
    """(age in days, illuminated fraction 0..1, phase name)."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    age = (dt - previous_new_moon(dt)).total_seconds() / 86400
    angle = 2 * math.pi * age / SYNODIC
    illum = (1 - math.cos(angle)) / 2
    p = age / SYNODIC
    if p < 0.02 or p > 0.98:
        name = "محاق"
    elif p < 0.23:
        name = "هلال متزايد"
    elif p < 0.27:
        name = "تربيع أوّل"
    elif p < 0.48:
        name = "أحدب متزايد"
    elif p < 0.52:
        name = "بدر"
    elif p < 0.73:
        name = "أحدب متناقص"
    elif p < 0.77:
        name = "تربيع أخير"
    else:
        name = "هلال متناقص"
    return age, illum, name


def describe(dt: datetime, utc_offset_hours: float = 0.0) -> List[str]:
    age, illum, name = state(dt)
    tz = timezone(timedelta(hours=utc_offset_hours))
    lines = [f"القمر {name}، عمره {age:.1f} يومًا منذ الاقتران، والمضاء من قرصه {round(illum * 100)}٪."]
    for n, t in next_phases(dt, 8):
        lt = t.astimezone(tz)
        lines.append(f"{n}: {lt.strftime('%Y-%m-%d')} الساعة {lt.strftime('%H:%M')}")
    lines.append("الاقتران الفلكي ليس رؤية الهلال: بداية الشهر الهجري تتوقّف على الرؤية أو الحساب المعتمد في بلدك، "
                 "وعادةً يُرى الهلال بعد الاقتران بيوم تقريبًا.")
    return lines
