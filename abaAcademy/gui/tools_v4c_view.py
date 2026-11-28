# -*- coding: utf-8 -*-
"""
abaAcademy.gui.tools_v4c_view
=============================

More 4.0 screens: triangles and sequences, the phases of the Moon,
the bit lab and JSON tool, and the world clock.
"""

from __future__ import annotations

import random
from datetime import datetime, timezone

import wx

from .tool_base import ChoiceQuiz, ToolDialog, parse_float


def _nums(ctrl):
    return [parse_float(p) for p in ctrl.GetValue().replace("،", ",").split(",") if p.strip()]


class TrianglesSequencesDialog(ToolDialog):
    TITLE = "حلّ المثلثات والمتتاليات"
    SIZE = (800, 640)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..math_engine import triangles_sequences as ts
        self.ts = ts
        self.add_text("حلّ أيّ مثلث من ثلاثة من أجزائه بقانوني الجيوب وجيب التمام وقانون هيرون، ومنها الحالة الملتبسة "
                      "ذات الحلّين؛ وتعرّف على المتتالية الحسابية أو الهندسية من حدودها الأولى، واحسب حدّها النوني ومجموعها.")
        self.mode = self.add_choice("المطلوب", ts.MODES + ["متتالية من حدودها الأولى"], 0)
        self.values = self.add_entry("القيم مفصولة بفواصل (الزوايا بالدرجات)", on_enter=self._run)
        self.n = self.add_entry("للمتتالية: رقم الحدّ المطلوب (اختياري)", on_enter=self._run)
        self.add_buttons([("احسب", self._run)], close=False)
        self.out = self.add_output("الحلّ", height=200)
        self.add_buttons([])
        self.finish(self.values)

    def instructions(self) -> str:
        return "اختر المطلوب واكتب القيم بالترتيب المكتوب في اسمه، مثل 3، 4، 5، ثم Enter."

    def _run(self):
        m = self.mode.GetSelection()
        v = _nums(self.values)
        if m < len(self.ts.MODES):
            lines = self.ts.solve_triangle(m, v)
        else:
            n = int(parse_float(self.n.GetValue())) if self.n.GetValue().strip() else None
            lines = self.ts.describe_sequence(v, n)
        text = "\n".join(lines)
        self.out.SetValue(text)
        self._say(text)


class MoonDialog(ToolDialog):
    TITLE = "أطوار القمر"
    SIZE = (780, 600)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..science import moon
        self.m = moon
        self.add_text("طور القمر اليوم أو في أيّ تاريخ، وعمره ونسبة المضاء منه، ومواعيد المحاق والتربيعين والبدر القادمة "
                      "بخوارزمية جان ميوس الفلكية، بدقّة دقائق. الاقتران الفلكي غير رؤية الهلال التي يبدأ بها الشهر الهجري.")
        self.date = self.add_entry("التاريخ (سنة-شهر-يوم، فارغ لليوم)", on_enter=self._run)
        now = datetime.now().astimezone()
        off = (now.utcoffset().total_seconds() / 3600) if now.utcoffset() else 0
        self.offset = self.add_entry("فرق توقيتك عن التوقيت العالمي بالساعات", f"{off:g}")
        self.add_buttons([("اعرض", self._run)], close=False)
        self.list = self.add_list("القمر", [], height=200, on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.date)
        self._run()

    def instructions(self) -> str:
        return "اترك التاريخ فارغًا لليوم أو اكتبه مثل 2027-03-10، ثم اضغط اعرض. الأوقات بتوقيتك."

    def _run(self):
        t = self.date.GetValue().strip().translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))
        if t:
            try:
                dt = datetime.strptime(t, "%Y-%m-%d").replace(hour=12, tzinfo=timezone.utc)
            except ValueError:
                raise ValueError("اكتب التاريخ بالصيغة سنة-شهر-يوم، مثل 2027-03-10.")
        else:
            dt = datetime.now(timezone.utc)
        lines = self.m.describe(dt, parse_float(self.offset.GetValue() or "0"))
        self.list.Set(lines)
        self.select_index(self.list, 0)
        self._say(lines[0])

    def on_enter_key(self) -> bool:
        if self.FindFocus() is self.list:
            self._say(self.list.GetStringSelection())
            return True
        return False


class BitsJsonDialog(ToolDialog):
    TITLE = "مختبر البتّات ومنسّق JSON"
    SIZE = (820, 700)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..codelab import data_tools as d
        self.d = d
        self.add_text("العمليات على البتّات بعرض 8 أو 16 أو 32 أو 64 بتًّا، تُقرأ البتّات أربعًا أربعًا مع قيمتها بإشارة "
                      "وبلا إشارة. ومنسّق JSON: يفحص المستند ويذكر أوّل خطأ بسطره وعموده، وينسّقه أو يضغطه، ويعرض كل "
                      "قيمة بمسارها لتتصفّح البنية سطرًا سطرًا.")
        self.op = self.add_choice("عملية البتّات", d.OPS, 0)
        self.width = self.add_choice("العرض", ["8", "16", "32", "64"], 0)
        self.a = self.add_entry("العدد الأوّل (عشري أو 0b أو 0x)")
        self.b = self.add_entry("العدد الثاني", on_enter=self._bits)
        self.add_buttons([("احسب", self._bits)], close=False)
        self.json = self.add_entry("مستند JSON", multiline=True, height=110)
        self.add_buttons([("افحص", self._check), ("نسّق", self._pretty), ("اضغط", self._minify),
                          ("المسارات", self._paths)], close=False)
        self.list = self.add_list("الناتج", [], height=150, on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.a)

    def instructions(self) -> str:
        return "للبتّات اختر العملية والعرض واكتب العددين ثم احسب. لـ JSON الصق المستند ثم افحص أو نسّق أو اعرض المسارات."

    def _show(self, lines):
        self.list.Set(lines)
        if lines:
            self.select_index(self.list, 0)
        self._say(" ".join(lines[:4]))

    def on_enter_key(self) -> bool:
        if self.FindFocus() is self.a:
            self._bits()
            return True
        if self.FindFocus() is self.list:
            self._say(self.list.GetStringSelection())
            return True
        return False

    def _bits(self):
        self._show(self.d.bit_op(self.op.GetSelection(), self.a.GetValue(), self.b.GetValue(),
                                 int(self.width.GetStringSelection())))

    def _check(self):
        self._say(self.d.check(self.json.GetValue())[1])

    def _pretty(self):
        self.json.SetValue(self.d.pretty(self.json.GetValue()))
        self._say("نُسّق المستند.")

    def _minify(self):
        self.json.SetValue(self.d.minify(self.json.GetValue()))
        self._say("ضُغط المستند في سطر واحد.")

    def _paths(self):
        self._show(self.d.paths(self.json.GetValue()))


class WorldClockDialog(ToolDialog):
    TITLE = "الساعة العالمية"
    SIZE = (760, 620)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..tools import world_clock as w
        self.w = w
        self.add_text("الوقت الآن في العواصم العربية ومدن العالم بقاعدة المناطق الزمنية الدولية، فالتوقيت الصيفي صحيح "
                      "دائمًا؛ ومخطّط مواعيد يحوّل وقتًا في مدينة إلى سائر المدن.")
        self.list = self.add_list("الوقت الآن", [], height=200,
                                  on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.city = self.add_choice("المدينة", w.NAMES, 2)
        self.time = self.add_entry("الوقت فيها بنظام 24 ساعة (Enter)", "18:00", on_enter=self._convert)
        self.add_buttons([("حدّث الوقت الآن", self._now), ("حوّل", self._convert)], close=False)
        self.add_buttons([])
        self.finish(self.list)
        self._now(quiet=True)

    def instructions(self) -> str:
        return "تنقّل في المدن بالأسهم لتسمع الوقت فيها. للتحويل اختر المدينة واكتب الوقت ثم Enter."

    def _now(self, quiet=False):
        if not self.w.available():
            self.list.Set(["قاعدة المناطق الزمنية غير موجودة في هذه النسخة."])
            return
        rows = self.w.now_all()
        self.list.Set(rows)
        self.select_index(self.list, 0)
        if not quiet:
            self._say(rows[0])

    def _convert(self):
        rows = self.w.convert(self.time.GetValue(), self.city.GetSelection())
        self.list.Set(rows)
        self.select_index(self.list, 0)
        self.list.SetFocus()
        self._say(rows[0])

    def on_enter_key(self) -> bool:
        if self.FindFocus() is self.list:
            self._say(self.list.GetStringSelection())
            return True
        return False
