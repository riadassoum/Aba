# -*- coding: utf-8 -*-
"""
abaAcademy.codelab.data_tools
=============================

مختبر البتّات ومنسّق JSON — two programmer's tools. The bit lab shows
whole numbers in binary at a chosen width and applies AND, OR, XOR, NOT,
shifts, and two's complement, saying the bits aloud in groups of four. The
JSON tool checks a document and reports the first error with its line and
column in Arabic, formats or minifies it, and lists every value with its
path (users[0].name) so a structure can be explored line by line.
"""

from __future__ import annotations

import json
from typing import Any, List, Tuple

OPS = ["AND (و)", "OR (أو)", "XOR (أو الحصرية)", "NOT (النفي) للأوّل", "إزاحة لليسار بعدد الثاني",
       "إزاحة لليمين بعدد الثاني", "المتمّم الثنائي (السالب) للأوّل"]


def _int(text: str) -> int:
    t = text.strip().translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")).lower().replace("_", "")
    if not t:
        raise ValueError("اكتب عددًا.")
    try:
        if t.startswith(("0b", "-0b")):
            return int(t, 2)
        if t.startswith(("0x", "-0x")):
            return int(t, 16)
        return int(t)
    except ValueError:
        raise ValueError(f"{text} ليس عددًا صحيحًا (عشري، أو ثنائي يبدأ بـ 0b، أو ست عشري يبدأ بـ 0x).")


def bits(n: int, width: int) -> str:
    mask = (1 << width) - 1
    s = format(n & mask, f"0{width}b")
    return " ".join(s[i:i + 4] for i in range(0, width, 4))


def describe(n: int, width: int) -> str:
    mask = (1 << width) - 1
    u = n & mask
    signed = u - (1 << width) if u >> (width - 1) else u
    return f"{bits(n, width)}، أي {u} بلا إشارة و{signed} بإشارة، وست عشريًّا 0x{u:X}"


def bit_op(i: int, a_text: str, b_text: str, width: int = 8) -> List[str]:
    if width not in (8, 16, 32, 64):
        raise ValueError("العرض 8 أو 16 أو 32 أو 64 بتًّا.")
    a = _int(a_text)
    mask = (1 << width) - 1
    lines = [f"الأوّل: {describe(a, width)}."]
    if i in (0, 1, 2, 4, 5):
        b = _int(b_text)
        if i in (4, 5) and not 0 <= b < width:
            raise ValueError(f"عدد خانات الإزاحة من 0 إلى {width - 1}.")
        if i < 4:
            lines.append(f"الثاني: {describe(b, width)}.")
        r = {0: a & b, 1: a | b, 2: a ^ b, 4: (a << b), 5: (a & mask) >> b}[i]
        rule = {0: "البتّ 1 حيث كلاهما 1", 1: "البتّ 1 حيث أحدهما على الأقلّ 1", 2: "البتّ 1 حيث يختلفان",
                4: f"كل بتّ ينتقل {b} خانة لليسار، أي ضرب في 2 أس {b}، وما خرج من العرض يضيع",
                5: f"كل بتّ ينتقل {b} خانة لليمين، أي قسمة صحيحة على 2 أس {b}"}[i]
        lines.append(f"القاعدة: {rule}.")
    elif i == 3:
        r = ~a
        lines.append("القاعدة: كل 0 يصير 1 وكل 1 يصير 0.")
    else:
        r = -a
        lines.append("القاعدة: اعكس كل البتّات ثم أضف واحدًا، فتحصل على سالب العدد.")
    lines.append(f"الناتج: {describe(r, width)}.")
    return lines


# -- JSON --------------------------------------------------------------------

def check(text: str) -> Tuple[Any, str]:
    try:
        return json.loads(text), "مستند JSON صحيح."
    except json.JSONDecodeError as e:
        why = {"Expecting value": "متوقَّع قيمة", "Expecting property name enclosed in double quotes":
               "متوقَّع اسم خاصّية بين علامتي تنصيص مزدوجة", "Expecting ',' delimiter": "متوقَّعة فاصلة",
               "Expecting ':' delimiter": "متوقَّعة نقطتان", "Extra data": "بيانات زائدة بعد نهاية المستند",
               "Unterminated string starting at": "نصّ لم تُغلق علامة تنصيصه",
               "Invalid control character at": "حرف تحكّم غير مسموح داخل نصّ",
               "Illegal trailing comma before end of array": "فاصلة زائدة قبل نهاية المصفوفة",
               "Illegal trailing comma before end of object": "فاصلة زائدة قبل نهاية الكائن"}.get(e.msg, e.msg)
        return None, f"خطأ في السطر {e.lineno}، العمود {e.colno}: {why}."


def pretty(text: str, indent: int = 2) -> str:
    obj, msg = check(text)
    if obj is None and msg != "مستند JSON صحيح.":
        raise ValueError(msg)
    return json.dumps(obj, ensure_ascii=False, indent=indent)


def minify(text: str) -> str:
    obj, msg = check(text)
    if obj is None and msg != "مستند JSON صحيح.":
        raise ValueError(msg)
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def _kind(v) -> str:
    return {dict: "كائن", list: "مصفوفة", str: "نصّ", bool: "منطقي", int: "عدد", float: "عدد",
            type(None): "فارغ (null)"}[type(v)]


def paths(text: str, limit: int = 2000) -> List[str]:
    obj, msg = check(text)
    if obj is None and msg != "مستند JSON صحيح.":
        raise ValueError(msg)
    out: List[str] = []

    def walk(v, p):
        if len(out) >= limit:
            return
        if isinstance(v, dict):
            out.append(f"{p or 'الجذر'}: كائن فيه {len(v)} خاصّية")
            for k, x in v.items():
                walk(x, f"{p}.{k}" if p else str(k))
        elif isinstance(v, list):
            out.append(f"{p or 'الجذر'}: مصفوفة فيها {len(v)} عنصرًا")
            for i, x in enumerate(v):
                walk(x, f"{p}[{i}]")
        else:
            shown = json.dumps(v, ensure_ascii=False)
            out.append(f"{p or 'الجذر'}: {_kind(v)} {shown}")
    walk(obj, "")
    return out
