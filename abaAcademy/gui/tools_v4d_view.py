# -*- coding: utf-8 -*-
"""
abaAcademy.gui.tools_v4d_view
=============================

The last 4.0 screens: Qur'an statistics, foreign-language braille, ions
and formulas, the rhyme dictionary, the CPU emulator, finite automata and
the worksheet generator.
"""

from __future__ import annotations

import random

import wx

from .tool_base import ChoiceQuiz, ToolDialog, parse_float


class _ListScreen(ToolDialog):
    """A screen whose results go to one list read line by line."""

    def _show(self, rows, say_first=True):
        self.list.Set(rows)
        if rows:
            self.select_index(self.list, 0)
            self.list.SetFocus()
            if say_first:
                self._say(rows[0])

    def on_enter_key(self) -> bool:
        f = self.FindFocus()
        if getattr(self, "quizList", None) is not None and f is self.quizList:
            self.quiz.answer()
            return True
        if f is self.list:
            self._say(self.list.GetStringSelection())
            return True
        return False


class QuranStatsDialog(_ListScreen):
    TITLE = "إحصاءات القرآن الكريم"
    SIZE = (800, 640)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..quran_engine import stats
        self.st = stats
        self.add_text("أعداد الآيات والكلمات والحروف لكل سورة وللقرآن كله، وأطول السور وأقصرها، وأكثر الكلمات ورودًا، "
                      "وكم مرّة وردت كلمة ومواضعها. الأعداد محسوبة من رسم النصّ العثماني في الأكاديمية، والأعداد المأثورة "
                      "في كتب علوم القرآن تختلف باختلاف طريقة العدّ.")
        self.surah = self.add_choice("السورة", [f"{i}. {stats.surah_name(i)}" for i in range(1, 115)], 0)
        self.add_buttons([("إحصاء السورة", self._surah), ("القرآن كله", self._total),
                          ("ترتيب السور بالآيات", lambda: self._show(stats.ranking("ayat"))),
                          ("ترتيب السور بالكلمات", lambda: self._show(stats.ranking("words"))),
                          ("أكثر الكلمات ورودًا", lambda: self._show(stats.frequent(60)))], close=False)
        self.word = self.add_entry("كم مرّة وردت هذه الكلمة؟ (Enter)", on_enter=self._word)
        self.list = self.add_list("النتيجة", [], height=200, on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.surah)

    def instructions(self) -> str:
        return ("اختر السورة واضغط إحصاء السورة، أو اكتب كلمة كما تُكتب في المصحف أو بالإملاء الحديث لتعرف عدد ورودها "
                "بهذه الصيغة نفسها؛ الكلمة مع الواو أو الباء صيغة أخرى.")

    def _surah(self):
        self._show(self.st.surah_stats(self.surah.GetSelection() + 1))

    def _total(self):
        self._show(self.st.totals())

    def _word(self):
        n, places = self.st.occurrences(self.word.GetValue())
        self._show([f"وردت {n} مرّة بهذه الصيغة." if n else "لم ترد بهذه الصيغة."] + places)


class ForeignBrailleDialog(_ListScreen):
    TITLE = "برايل الإنجليزي والفرنسي"
    SIZE = (800, 640)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..braille import foreign
        self.f = foreign
        self.rng = random.Random()
        self.add_text("برايل غير المختصر (الدرجة الأولى) للإنجليزية كما في برايل الإنجليزية الموحّدة، وللفرنسية بحروفها "
                      "المنبورة وأرقامها، تحويلًا إلى برايل وبالعكس مع وصف نقاط كل حرف، واختبارًا على الحروف.")
        self.lang = self.add_choice("اللغة", ["الإنجليزية", "الفرنسية"], 0)
        self.text = self.add_entry("النصّ أو خلايا برايل", multiline=True, height=80)
        self.add_buttons([("إلى برايل", self._to), ("من برايل", self._from), ("صف النقاط", self._describe),
                          ("انسخ الناتج", self._copy)], close=False)
        self.out = self.add_output("الناتج", height=60)
        self.list = self.add_list("النقاط حرفًا حرفًا", [], height=110,
                                  on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.prompt = self.add_text("")
        self.quizList = self.add_list("الاختبار: اختر ثم Enter", [], height=90)
        self.quiz = ChoiceQuiz(self, self.quizList, lambda: self.f.make_question(self._code(), self.rng),
                               prompt_ctrl=self.prompt)
        self.add_buttons([("ابدأ الاختبار", self.quiz.next), ("نتيجتي", lambda: self._say(self.quiz.score_text()))])
        self.finish(self.text)

    def instructions(self) -> str:
        return "اكتب النصّ واضغط إلى برايل، أو الصق خلايا برايل واضغط من برايل. الاختبار في الفرنسية على الحروف المنبورة."

    def _code(self):
        return "fr" if self.lang.GetSelection() == 1 else "en"

    def _to(self):
        r = self.f.to_braille(self.text.GetValue(), self._code())
        self.out.SetValue(r)
        self._say("تمّ التحويل. الناتج في المربّع تقرؤه بسطر برايل.")

    def _from(self):
        r = self.f.from_braille(self.text.GetValue(), self._code())
        self.out.SetValue(r)
        self._say(r)

    def _describe(self):
        self._show(self.f.describe(self.text.GetValue()[:200], self._code()))

    def _copy(self):
        if self.out.GetValue() and wx.TheClipboard.Open():
            wx.TheClipboard.SetData(wx.TextDataObject(self.out.GetValue()))
            wx.TheClipboard.Close()
            self._say("نُسخ.")


class IonsDialog(_ListScreen):
    TITLE = "الأيونات والصيغ الكيميائية"
    SIZE = (800, 640)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..science import ions
        self.i = ions
        self.rng = random.Random()
        self.add_text("الأيونات الشائعة بشحناتها وأسمائها، وصيغة المركّب الأيوني من أيّ أيونين بموازنة الشحنات مع اسمه "
                      "بالعربية والإنجليزية، واختبار على الشحنات والصيغ.")
        self.cat = self.add_choice("الأيون الموجب", [f"{x.ar} {x.formula}{ions.charge_text(x.charge)}" for x in ions.CATIONS], 2)
        self.an = self.add_choice("الأيون السالب", [f"{x.ar} {x.formula}{ions.charge_text(x.charge)}" for x in ions.ANIONS], 1)
        self.add_buttons([("كوّن المركّب", self._make), ("جدول الأيونات", lambda: self._show(ions.table()))], close=False)
        self.list = self.add_list("النتيجة", [], height=150, on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.prompt = self.add_text("")
        self.quizList = self.add_list("الاختبار: اختر ثم Enter", [], height=90)
        self.quiz = ChoiceQuiz(self, self.quizList, lambda: ions.make_question(self.rng), prompt_ctrl=self.prompt)
        self.add_buttons([("ابدأ الاختبار", self.quiz.next), ("نتيجتي", lambda: self._say(self.quiz.score_text()))])
        self.finish(self.cat)

    def instructions(self) -> str:
        return "اختر الأيونين ثم كوّن المركّب لتسمع الصيغة وطريقة موازنة الشحنات والاسم."

    def _make(self):
        f, steps = self.i.compound(self.i.CATIONS[self.cat.GetSelection()], self.i.ANIONS[self.an.GetSelection()])
        self._show(steps)
        self._say(" ".join(steps))


class RhymesDialog(_ListScreen):
    TITLE = "معجم القوافي"
    SIZE = (760, 600)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..arabic_lab import rhymes
        self.r = rhymes
        self.add_text("للشاعر ولدرس القافية: اكتب كلمة فتسمع كلمات المعجم المشكولة التي تنتهي نهايتها، من معجم عرموز "
                      "المفتوح. اختر عدد الحروف الأخيرة التي يجب أن تتّفق.")
        self.word = self.add_entry("الكلمة أو النهاية (Enter)", on_enter=self._find)
        self.n = self.add_choice("الحروف المتّفقة في آخرها", ["حرفان (الرويّ وما قبله)", "حرف واحد (الرويّ)",
                                                            "ثلاثة أحرف", "أربعة أحرف"], 0)
        self.add_buttons([("ابحث", self._find), ("الحروف حسب كثرة الكلمات", lambda: self._show(rhymes.count_by_rawi()))],
                         close=False)
        self.list = self.add_list("الكلمات", [], height=220, on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.word)

    def instructions(self) -> str:
        return "اكتب الكلمة واضغط Enter، ثم تنقّل في الكلمات بالأسهم. القائمة مرتّبة من الأقصر إلى الأطول."

    def _find(self):
        n = [2, 1, 3, 4][self.n.GetSelection()]
        rows = self.r.find(self.word.GetValue(), n)
        self._show(rows, say_first=False)
        self._say(f"{len(rows)} كلمة." + (f" منها {'، '.join(rows[:6])}" if rows else ""))


class CpuDialog(_ListScreen):
    TITLE = "محاكي المعالج"
    SIZE = (820, 720)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..codelab import cpu
        self.c = cpu
        self.machine = None
        self.add_text("حاسوب تعليمي صغير بأربعة سجلّات A وB وC وD وذاكرة من 256 خانة ولغة تجميع بسيطة: MOV وADD وSUB "
                      "وMUL وDIV وINC وDEC وCMP والقفز JMP وJE وJNE وJG وJL، وLOAD وSTORE للذاكرة، وOUT للإخراج، وHLT للتوقّف. "
                      "شغّل البرنامج كله أو خطوة خطوة وتسمع ما تغيّر في كل خطوة.")
        self.example = self.add_choice("مثال جاهز", list(cpu.EXAMPLES), 0, on_change=self._example)
        self.src = self.add_entry("البرنامج", multiline=True, height=150, value=next(iter(cpu.EXAMPLES.values())))
        self.add_buttons([("شغّل", self._run), ("خطوة", self._step), ("من البداية", self._reset),
                          ("الحالة", lambda: self._say(cpu.state(self.machine) if self.machine else "لم يبدأ البرنامج."))],
                         close=False)
        self.list = self.add_list("الخطوات", [], height=180, on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.src)

    def instructions(self) -> str:
        return ("اختر مثالًا أو اكتب برنامجك، ثم اضغط شغّل لترى كل الخطوات، أو خطوة لتنفّذ أمرًا واحدًا. زرّ الحالة يقرأ "
                "السجلّات والذاكرة والإخراج.")

    def _example(self):
        self.src.SetValue(self.c.EXAMPLES[self.example.GetStringSelection()])
        self._reset()

    def _reset(self):
        self.machine = None
        self.list.Set([])
        self._say("أُعيد البرنامج إلى البداية.")

    def _run(self):
        self.prog, self.labels = self.c.assemble(self.src.GetValue())
        m, trace = self.c.run(self.src.GetValue())
        self.machine = m
        self._show([self.c.state(m)] + trace)

    def _step(self):
        if self.machine is None:
            self.prog, self.labels = self.c.assemble(self.src.GetValue())
            self.machine = self.c.Machine()
            self.list.Set([])
        msg = self.c.step(self.machine, self.prog, self.labels)
        self.list.Append(msg)
        self.select_index(self.list, self.list.GetCount() - 1)
        self._say(msg)


class AutomataDialog(_ListScreen):
    TITLE = "الآلات المنتهية"
    SIZE = (800, 680)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..codelab import automata
        self.a = automata
        self.add_text("الآلة المنتهية الحتمية أوّل نموذج للحوسبة: حالات وحالة بداية وحالات قبول وانتقالات. عرّف الآلة ثم "
                      "مرّر عليها كلمات وتسمع كل انتقال، وهل قبلت الكلمة.")
        self.example = self.add_choice("مثال جاهز", list(automata.EXAMPLES), 0, on_change=self._example)
        self.spec = self.add_entry("تعريف الآلة: سطر البداية، وسطر القبول، ثم الانتقالات (حالة حرف حالة)",
                                   multiline=True, height=130, value=next(iter(automata.EXAMPLES.values())))
        self.word = self.add_entry("الكلمة (Enter)", on_enter=self._run)
        self.add_buttons([("مرّر الكلمة", self._run), ("صف الآلة", self._describe),
                          ("كلمات تقبلها", self._accepted)], close=False)
        self.list = self.add_list("الخطوات", [], height=170, on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.word)

    def instructions(self) -> str:
        return "اختر مثالًا أو عرّف آلتك، واكتب الكلمة ثم Enter. زرّ كلمات تقبلها يعرض أقصر الكلمات المقبولة."

    def _example(self):
        self.spec.SetValue(self.a.EXAMPLES[self.example.GetStringSelection()])

    def _dfa(self):
        return self.a.parse(self.spec.GetValue())

    def _run(self):
        ok, steps = self.a.run(self._dfa(), self.word.GetValue().strip())
        self._show([("مقبولة." if ok else "مرفوضة.")] + steps)

    def _describe(self):
        self._say(self.a.describe(self._dfa()))

    def _accepted(self):
        self._show(self.a.accepted_words(self._dfa()) or ["لا تقبل الآلة كلمة قصيرة."])


class WorksheetsDialog(_ListScreen):
    TITLE = "مولّد أوراق العمل"
    SIZE = (800, 660)

    def __init__(self, parent, academy, speech):
        super().__init__(parent, academy, speech)
        from ..teacher import worksheets
        self.w = worksheets
        self.items = []
        self.add_text("للمعلّم: ورقة عمل بتمارين جديدة كل مرّة ومفتاح إجاباتها في صفحة مستقلّة، تحفظها صفحة بخطّ كبير "
                      "للطباعة، أو ملفًّا نصّيًّا يأخذه برنامج برايل للطابعة البارزة.")
        self.kind = self.add_choice("النوع", worksheets.KINDS, 0)
        self.level = self.add_choice("المستوى", worksheets.LEVELS, 0)
        self.count = self.add_entry("عدد التمارين", "20")
        self.title = self.add_entry("عنوان الورقة", "ورقة عمل")
        self.size = self.add_entry("حجم الخطّ في الصفحة المطبوعة", "22")
        self.add_buttons([("ولّد", self._make), ("احفظ صفحة للطباعة", lambda: self._save("html")),
                          ("احفظ ملفًّا نصّيًّا لبرايل", lambda: self._save("txt"))], close=False)
        self.list = self.add_list("التمارين والإجابات", [], height=200,
                                  on_activate=lambda: self._say(self.list.GetStringSelection()))
        self.add_buttons([])
        self.finish(self.kind)

    def instructions(self) -> str:
        return "اختر النوع والمستوى وعدد التمارين، ثم ولّد. كل سطر في القائمة تمرين وإجابته. ثم احفظ الورقة."

    def _make(self):
        n = max(1, min(100, int(parse_float(self.count.GetValue() or "20"))))
        self.items = self.w.make(self.kind.GetSelection(), self.level.GetSelection(), n)
        self._show([f"{i}. {q} الإجابة: {a}" for i, (q, a) in enumerate(self.items, 1)], say_first=False)
        self._say(f"وُلّدت {len(self.items)} تمرينًا.")

    def _save(self, kind):
        if not self.items:
            self._make()
        title = self.title.GetValue().strip() or "ورقة عمل"
        wild = "صفحة ويب (*.html)|*.html" if kind == "html" else "ملفّ نصّي (*.txt)|*.txt"
        with wx.FileDialog(self, "احفظ ورقة العمل", defaultFile=f"{title}.{kind}", wildcard=wild,
                           style=wx.FD_SAVE | wx.FD_OVERWRITE_PROMPT) as fd:
            if fd.ShowModal() != wx.ID_OK:
                return
            path = fd.GetPath()
        text = (self.w.as_html(title, self.items, int(parse_float(self.size.GetValue() or "22")))
                if kind == "html" else self.w.as_text(title, self.items))
        with open(path, "w", encoding="utf-8") as f:
            f.write(text)
        self._say("حُفظت الورقة ومفتاح إجاباتها.")
