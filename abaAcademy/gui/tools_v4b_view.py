# -*- coding: utf-8 -*-
"""
abaAcademy.gui.tools_v4b_view
=============================

More 4.0 screens: vectors and complex numbers, the graph-algorithms lab,
physical constants and SI prefixes, the dictation checker, everyday
percentages and money, and passwords.
"""

from __future__ import annotations

import random

import wx

from .tool_base import ChoiceQuiz, ToolDialog, parse_float


def _lines_to(dialog, ctrl, lines):
    text = "\n".join(lines)
    ctrl.SetValue(text)
    dialog._say(text)


class VectorsComplexDialog(ToolDialog):
    TITLE = "المتّجهات والأعداد المركّبة"
    SIZE = (800, 640)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..math_engine import vectors_complex as vc
        self.vc = vc
        self.add_text("احسب بالمتّجهات في بعدين أو ثلاثة، وبالأعداد المركّبة، مع القانون في كل خطوة. اكتب المتّجه "
                      "أعدادًا مفصولة بفواصل مثل 3، 4، والعدد المركّب مثل 3+4i.")
        self.mode = self.add_choice("النوع", ["المتّجهات", "الأعداد المركّبة"], 0, on_change=self._mode)
        self.op = self.add_choice("العملية", vc.VECTOR_OPS, 0)
        self.a = self.add_entry("الأوّل")
        self.b = self.add_entry("الثاني")
        self.c = self.add_entry("الثالث (لحجم متوازي السطوح فقط)", on_enter=self._run)
        self.add_buttons([("احسب", self._run)], close=False)
        self.out = self.add_output("الحلّ", height=160)
        self.add_buttons([])
        self.finish(self.a)

    def instructions(self) -> str:
        return "اختر النوع والعملية، واكتب القيم، ثم احسب. Enter في الخانة الأخيرة يحسب."

    def _mode(self):
        ops = self.vc.VECTOR_OPS if self.mode.GetSelection() == 0 else self.vc.COMPLEX_OPS
        self.op.Set(ops)
        self.op.SetSelection(0)

    def on_enter_key(self) -> bool:
        if self.FindFocus() in (self.a, self.b):
            self._run()
            return True
        return False

    def _run(self):
        i = self.op.GetSelection()
        if self.mode.GetSelection() == 0:
            a = self.vc.parse_vector(self.a.GetValue())
            if i == 0:
                b = a
            elif i == 7:
                b = [parse_float(self.b.GetValue())]
            else:
                b = self.vc.parse_vector(self.b.GetValue())
            c = self.vc.parse_vector(self.c.GetValue()) if i == 6 else None
            lines = self.vc.vector_op(i, a, b, c)
        else:
            z = self.vc.parse_complex(self.a.GetValue())
            w = self.vc.parse_complex(self.b.GetValue()) if i not in (3, 4) else 0j
            lines = self.vc.complex_op(i, z, w)
        _lines_to(self, self.out, lines)


class GraphLabDialog(ToolDialog):
    TITLE = "مختبر خوارزميات المخطّطات"
    SIZE = (820, 700)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..codelab import graphs
        self.g = graphs
        self.add_text("شغّل خوارزميات المخطّطات خطوة خطوة وتسمع كل خطوة: البحث بالعرض والعمق، وأقصر طريق، وأصغر "
                      "شجرة ممتدّة، والترتيب الطوبولوجي. المخطّط الجاهز طرق بين مدن عربية بمسافات تقريبية للتعليم "
                      "لا للسفر، ويمكنك كتابة مخطّطك: كل سطر عقدة عقدة وزن، مثل أ ب 5.")
        self.source = self.add_choice("المخطّط", ["طرق المدن العربية", "مخطّطي (غير موجّه)", "مخطّطي (موجّه)"], 0)
        self.edges = self.add_entry("حوافّ مخطّطك، سطر لكل حافّة", multiline=True, height=80,
                                    value="أ ب 4\nأ ج 2\nب ج 1\nب د 5\nج د 8\nد هـ 3")
        self.algo = self.add_choice("الخوارزمية", graphs.ALGOS, 0)
        self.start = self.add_entry("نقطة البداية", "القدس")
        self.goal = self.add_entry("الهدف (لأقصر طريق)", "حلب", on_enter=self._run)
        self.add_buttons([("شغّل", self._run), ("اعرض العقد", self._nodes)], close=False)
        self.steps = self.add_list("الخطوات", [], height=180,
                                   on_activate=lambda: self._say(self.steps.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.algo)

    def instructions(self) -> str:
        return ("اختر المخطّط والخوارزمية، واكتب البداية والهدف، ثم شغّل. السطر الأوّل في قائمة الخطوات هو النتيجة، "
                "وتحته الخطوات بالترتيب.")

    def _graph(self):
        k = self.source.GetSelection()
        if k == 0:
            return self.g.cities()
        return self.g.build(self.g.parse_edges(self.edges.GetValue()), directed=k == 2)

    def _nodes(self):
        g = self._graph()
        self._say(f"{len(g)} عقدة: " + "، ".join(sorted(g)))

    def _run(self):
        lines = self.g.run(self.algo.GetSelection(), self._graph(), self.start.GetValue().strip(),
                           self.goal.GetValue().strip())
        self.steps.Set(lines)
        self.select_index(self.steps, 0)
        self.steps.SetFocus()
        self._say(lines[0])

    def on_enter_key(self) -> bool:
        if self.FindFocus() is self.steps:
            self._say(self.steps.GetStringSelection())
            return True
        return False


class ConstantsDialog(ToolDialog):
    TITLE = "الثوابت الفيزيائية والبادئات"
    SIZE = (800, 660)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..science import constants as k
        self.k = k
        self.rng = random.Random()
        self.add_text("ثوابت الفيزياء والكيمياء بقيمها المعتمدة (CODATA 2018؛ والثوابت السبعة المعرِّفة لنظام الوحدات "
                      "مضبوطة بالتعريف منذ 2019)، وبادئات النظام الدولي من كويكتو إلى كويتا مع محوّل واختبار.")
        self.query = self.add_entry("ابحث عن ثابت بالاسم أو الرمز (Enter)", on_enter=self._search)
        self.list = self.add_list("الثوابت", [c.text() for c in k.CONSTANTS], height=150,
                                  on_activate=lambda: self._say(self.list.GetStringSelection()))
        names = ["بلا بادئة"] + [f"{p[0]} ({p[2]})" for p in k.PREFIXES]
        self.value = self.add_entry("قيمة للتحويل", "1")
        self.frm = self.add_choice("من البادئة", names, 10)
        self.to = self.add_choice("إلى البادئة", names, 0)
        self.add_buttons([("حوّل", self._convert), ("قائمة البادئات", self._prefixes)], close=False)
        self.prompt = self.add_text("")
        self.quizList = self.add_list("الاختبار: اختر ثم Enter", [], height=90)
        self.quiz = ChoiceQuiz(self, self.quizList, lambda: k.make_question(self.rng), prompt_ctrl=self.prompt)
        self.add_buttons([("ابدأ الاختبار", self.quiz.next), ("نتيجتي", lambda: self._say(self.quiz.score_text()))])
        self.finish(self.query)

    def instructions(self) -> str:
        return "تنقّل في الثوابت بالأسهم، أو ابحث باسم مثل بلانك. للتحويل اكتب القيمة واختر البادئتين."

    def _search(self):
        rows = [c.text() for c in self.k.search(self.query.GetValue())]
        self.list.Set(rows)
        if rows:
            self.select_index(self.list, 0)
            self.list.SetFocus()
        self._say(rows[0] if rows else "لا ثابت بهذا الاسم.")

    def _prefixes(self):
        self.list.Set(self.k.prefix_rows())
        self.select_index(self.list, 0)
        self.list.SetFocus()
        self._say("البادئات من الأكبر إلى الأصغر.")

    def _convert(self):
        r, why = self.k.convert_prefix(parse_float(self.value.GetValue()), self.frm.GetSelection() - 1,
                                       self.to.GetSelection() - 1)
        self._say(why)

    def on_enter_key(self) -> bool:
        f = self.FindFocus()
        if f is self.quizList:
            self.quiz.answer()
            return True
        if f is self.list:
            self._say(self.list.GetStringSelection())
            return True
        return False


class DictationCheckDialog(ToolDialog):
    TITLE = "مصحّح الإملاء والمقارنة"
    SIZE = (820, 700)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..tools import text_compare as tc
        self.tc = tc
        self.add_text("للمعلّم: الصق النصّ الأصلي ونصّ الطالب، فتُقارن الكلمات كما يصحّح المعلّم الإملاء: ما سقط، "
                      "وما زيد، وما كُتب خطأً مع الحروف المختلفة، والدرجة من مئة. وتصلح أيضًا لمراجعة نصّ محفوظ "
                      "على أصله.")
        self.original = self.add_entry("النصّ الأصلي", multiline=True, height=100)
        self.pupil = self.add_entry("نصّ الطالب", multiline=True, height=100)
        self.harakat = wx.CheckBox(self.panel, label="تجاهل الحركات")
        self.harakat.SetValue(True)
        self.hamza = wx.CheckBox(self.panel, label="تجاهل أشكال الهمزة")
        self.taa = wx.CheckBox(self.panel, label="تجاهل التاء المربوطة والألف المقصورة")
        self.punct = wx.CheckBox(self.panel, label="تجاهل علامات الترقيم")
        self.punct.SetValue(True)
        for c in (self.harakat, self.hamza, self.taa, self.punct):
            self.sizer.Add(c, 0, wx.ALL, 3)
        self.add_buttons([("صحّح", self._run)], close=False)
        self.list = self.add_list("الأخطاء", [], height=160,
                                  on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.original)

    def instructions(self) -> str:
        return "اكتب النصّين ثم اضغط صحّح. السطر الأوّل الدرجة، وتحته الأخطاء بالترتيب."

    def _run(self):
        o = self.tc.Options(self.harakat.GetValue(), self.hamza.GetValue(), self.taa.GetValue(), self.punct.GetValue())
        if not self.original.GetValue().strip():
            self._say("اكتب النصّ الأصلي أوّلًا.")
            return
        r = self.tc.compare(self.original.GetValue(), self.pupil.GetValue(), o)
        rows = [r.summary()] + r.items
        self.list.Set(rows)
        self.select_index(self.list, 0)
        self.list.SetFocus()
        self._say(rows[0])

    def on_enter_key(self) -> bool:
        if self.FindFocus() is self.list:
            self._say(self.list.GetStringSelection())
            return True
        return False


class EverydayDialog(ToolDialog):
    TITLE = "حسابات الحياة اليومية"
    SIZE = (800, 600)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..tools import everyday
        self.e = everyday
        self.add_text("الضريبة وتقسيم الفاتورة ومقارنة الأسعار ونسبة التغيّر والرحلات والوقود، بالخطوات (والنسب والخصومات في شاشة الكسور). "
                      "اكتب القيم مفصولة بفواصل بالترتيب المكتوب في اسم الحساب.")
        self.calc = self.add_choice("الحساب", everyday.CALCS, 0)
        self.values = self.add_entry("القيم (Enter للحساب)", on_enter=self._run)
        self.add_buttons([("احسب", self._run)], close=False)
        self.out = self.add_output("الحلّ", height=120)
        self.add_buttons([])
        self.finish(self.values)

    def instructions(self) -> str:
        return "اختر الحساب واكتب القيم بالترتيب، مثل 100، 11 لإضافة ضريبة 11٪ إلى 100، ثم Enter."

    def _run(self):
        vals = [parse_float(p) for p in self.values.GetValue().replace("،", ",").split(",") if p.strip()]
        _lines_to(self, self.out, self.e.calc(self.calc.GetSelection(), vals))


class PasswordsDialog(ToolDialog):
    TITLE = "كلمات المرور الآمنة"
    SIZE = (760, 560)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..tools import everyday
        self.e = everyday
        self.add_text("ولّد كلمة مرور قويّة بعشوائية نظام التشغيل الآمنة، أو عبارة مرور من كلمات عربية يسهل حفظها، "
                      "وافحص قوّة أيّ كلمة مرور. لا يُحفظ شيء مما تكتبه هنا ولا يُرسل.")
        self.length = self.add_entry("الطول", "16")
        self.kind = self.add_choice("النوع", ["حروف وأرقام ورموز", "حروف وأرقام", "عبارة من كلمات عربية"], 0)
        self.add_buttons([("ولّد", self._gen), ("انسخ", self._copy)], close=False)
        self.out = self.add_output("الناتج", height=50)
        self.check = self.add_entry("كلمة مرور لفحصها (Enter)", on_enter=self._check)
        self.add_buttons([("افحص", self._check)])
        self.finish(self.length)

    def instructions(self) -> str:
        return "اضغط ولّد ثم انسخ. الناتج يُقرأ حرفًا حرفًا بالأسهم في مربّعه."

    def _gen(self):
        k = self.kind.GetSelection()
        n = int(parse_float(self.length.GetValue() or "16"))
        pw = self.e.passphrase(max(4, n // 4)) if k == 2 else self.e.generate(n, symbols=k == 0)
        self.out.SetValue(pw)
        self.out.SetFocus()
        self._say(" ".join(pw) if k != 2 else pw)

    def _copy(self):
        if self.out.GetValue() and wx.TheClipboard.Open():
            wx.TheClipboard.SetData(wx.TextDataObject(self.out.GetValue()))
            wx.TheClipboard.Close()
            self._say("نُسخت.")

    def _check(self):
        bits, tips = self.e.strength(self.check.GetValue())
        self._say(" ".join(tips))
