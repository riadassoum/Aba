# -*- coding: utf-8 -*-
"""
abaAcademy.tools.world_clock
============================

الساعة العالمية — the time now in the capitals of the Arab world and the
world's main cities, using the IANA time-zone database (Python's zoneinfo,
with the tzdata package in the portable build, so daylight saving is
always right), and a meeting planner that converts a time in one city to
the others.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import List, Optional, Tuple

try:
    from zoneinfo import ZoneInfo
except Exception:                                   # pragma: no cover
    ZoneInfo = None

CITIES: List[Tuple[str, str]] = [
    ("القدس", "Asia/Gaza"), ("غزة", "Asia/Gaza"), ("بيروت", "Asia/Beirut"), ("دمشق", "Asia/Damascus"),
    ("عمّان", "Asia/Amman"), ("بغداد", "Asia/Baghdad"), ("الرياض", "Asia/Riyadh"), ("مكّة المكرّمة", "Asia/Riyadh"),
    ("الكويت", "Asia/Kuwait"), ("الدوحة", "Asia/Qatar"), ("المنامة", "Asia/Bahrain"), ("أبو ظبي", "Asia/Dubai"),
    ("مسقط", "Asia/Muscat"), ("صنعاء", "Asia/Aden"), ("القاهرة", "Africa/Cairo"), ("الخرطوم", "Africa/Khartoum"),
    ("طرابلس الغرب", "Africa/Tripoli"), ("تونس", "Africa/Tunis"), ("الجزائر", "Africa/Algiers"),
    ("الرباط", "Africa/Casablanca"), ("نواكشوط", "Africa/Nouakchott"), ("مقديشو", "Africa/Mogadishu"),
    ("جيبوتي", "Africa/Djibouti"), ("موروني", "Indian/Comoro"), ("إسطنبول", "Europe/Istanbul"),
    ("طهران", "Asia/Tehran"), ("كراتشي", "Asia/Karachi"), ("دلهي", "Asia/Kolkata"), ("جاكرتا", "Asia/Jakarta"),
    ("كوالالمبور", "Asia/Kuala_Lumpur"), ("بكين", "Asia/Shanghai"), ("طوكيو", "Asia/Tokyo"),
    ("سيدني", "Australia/Sydney"), ("موسكو", "Europe/Moscow"), ("برلين", "Europe/Berlin"), ("باريس", "Europe/Paris"),
    ("مدريد", "Europe/Madrid"), ("روما", "Europe/Rome"), ("لندن", "Europe/London"), ("نيويورك", "America/New_York"),
    ("تورنتو", "America/Toronto"), ("شيكاغو", "America/Chicago"), ("لوس أنجلوس", "America/Los_Angeles"),
    ("مكسيكو", "America/Mexico_City"), ("ساو باولو", "America/Sao_Paulo"), ("بوينس آيرس", "America/Argentina/Buenos_Aires"),
    ("لاغوس", "Africa/Lagos"), ("نيروبي", "Africa/Nairobi"), ("جوهانسبرغ", "Africa/Johannesburg"),
    ("التوقيت العالمي UTC", "UTC")]
NAMES = [c for c, _ in CITIES]


def available() -> bool:
    if ZoneInfo is None:
        return False
    try:
        ZoneInfo("Asia/Beirut")
        return True
    except Exception:
        return False


def _zone(i: int):
    return ZoneInfo(CITIES[i][1])


def _offset(dt: datetime) -> str:
    off = dt.utcoffset() or timedelta(0)
    mins = int(off.total_seconds() // 60)
    sign = "+" if mins >= 0 else "−"
    h, m = divmod(abs(mins), 60)
    return f"UTC{sign}{h}" + (f":{m:02d}" if m else "")


DAYS = ["الاثنين", "الثلاثاء", "الأربعاء", "الخميس", "الجمعة", "السبت", "الأحد"]


def fmt(dt: datetime) -> str:
    return f"{DAYS[dt.weekday()]} الساعة {dt.strftime('%H:%M')} ({_offset(dt)})"


def now_all(now: Optional[datetime] = None) -> List[str]:
    now = now or datetime.now(timezone.utc)
    return [f"{name}: {fmt(now.astimezone(_zone(i)))}" for i, name in enumerate(NAMES)]


def convert(hhmm: str, frm: int, targets: Optional[List[int]] = None,
            day: Optional[datetime] = None) -> List[str]:
    t = hhmm.strip().translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")).replace(".", ":")
    try:
        h, m = (int(x) for x in t.split(":")) if ":" in t else (int(t), 0)
        if not (0 <= h < 24 and 0 <= m < 60):
            raise ValueError
    except ValueError:
        raise ValueError("اكتب الوقت بنظام 24 ساعة، مثل 18:30.")
    base = (day or datetime.now(_zone(frm))).astimezone(_zone(frm))
    local = base.replace(hour=h, minute=m, second=0, microsecond=0)
    out = [f"الساعة {h:02d}:{m:02d} في {NAMES[frm]} تساوي:"]
    for i in (targets if targets is not None else range(len(CITIES))):
        if i == frm:
            continue
        o = local.astimezone(_zone(i))
        diff = (o.date() - local.date()).days
        when = "" if diff == 0 else (" من اليوم التالي" if diff > 0 else " من اليوم السابق")
        out.append(f"{NAMES[i]}: {o.strftime('%H:%M')}{when}")
    return out
