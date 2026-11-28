# -*- coding: utf-8 -*-
"""Press every button on every tool screen with empty input and with junk
input. A ValueError is a message to the learner and fine; any other
exception logged by a screen (or escaping) is a bug.

Skipped when wx or a display is not available (run under xvfb-run)."""

import logging
import os
import sys
import tempfile
import time
import traceback
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

try:
    import wx
    _app = wx.App(False) if wx.GetApp() is None else wx.GetApp()
    HAVE_WX = bool(wx.Display.GetCount())
except Exception:
    HAVE_WX = False

try:
    from abaAcademy.arabic_lab.rawi_build import ensure_host
    ensure_host()
except Exception:
    pass

# screens whose buttons open a file dialog or start long background work
SKIP_LABELS = ("احفظ", "افتح", "صدّر", "استورد", "اطبع", "حمّل", "نزّل", "تحديث", "إغلاق", "أغلق", "تنزيل",
               "اختر ملف", "حفظ", "طباعة", "تصدير")
JUNK = ["", "abc ؟؟ 1/0 ]]["]


def pump(n=4):
    for _ in range(n):
        wx.Yield()
        time.sleep(0.003)


class _Catch(logging.Handler):
    def __init__(self):
        super().__init__()
        self.records = []

    def emit(self, record):
        if record.exc_info:
            self.records.append(record)


@unittest.skipUnless(HAVE_WX, "wx with a display is required")
class TestFuzzToolScreens(unittest.TestCase):
    def test_buttons(self):
        from abaDesktop.core import build_academy
        from abaAcademy.gui import hub as hub_mod
        from abaAcademy.gui.hub_catalog import CATALOG
        from abaAcademy.gui.tool_base import ToolDialog

        academy = build_academy(tempfile.mkdtemp())
        academy.settings._store.set_setting("onboarded", "1")
        catcher = _Catch()
        logging.getLogger("aba").addHandler(catcher)
        failures, screens = [], []

        def fake_show_child(self, dlg):
            try:
                dlg.Show()
                pump()
                screens.append(type(dlg).__name__)
                if os.environ.get("ABA_FUZZ_VERBOSE"):
                    print("screen", type(dlg).__name__, flush=True)
                texts = [c for c in _walk(dlg) if isinstance(c, wx.TextCtrl) and c.IsEditable()]
                buttons = [c for c in _walk(dlg) if isinstance(c, wx.Button)
                           and not any(k in c.GetLabel() for k in SKIP_LABELS)]
                for junk in JUNK:
                    for t in texts:
                        t.SetValue(junk)
                    for b in buttons:
                        before = len(catcher.records)
                        if os.environ.get("ABA_FUZZ_VERBOSE"):
                            print("  button", b.GetLabel(), repr(junk), flush=True)
                        evt = wx.CommandEvent(wx.wxEVT_BUTTON, b.GetId())
                        evt.SetEventObject(b)
                        try:
                            b.GetEventHandler().ProcessEvent(evt)
                            pump(2)
                        except Exception:
                            failures.append(f"{type(dlg).__name__} / {b.GetLabel()} / {junk!r}: "
                                            f"{traceback.format_exc(limit=4)}")
                        for r in catcher.records[before:]:
                            failures.append(f"{type(dlg).__name__} / {b.GetLabel()} / {junk!r}: "
                                            f"{''.join(traceback.format_exception(*r.exc_info))[-600:]}")
                        if not dlg:
                            return
            except Exception:
                failures.append(f"{type(dlg).__name__}: {traceback.format_exc(limit=4)}")
            finally:
                try:
                    if dlg:
                        dlg.close_screen(force=True) if hasattr(dlg, "close_screen") else None
                        dlg.Destroy()
                except Exception:
                    pass
                pump()

        hub_mod.HubDialog.show_child = fake_show_child
        # confirmations and file pickers would wait for a person: answer No / Cancel
        wx.MessageBox = lambda *a, **k: wx.NO
        wx.Dialog.ShowModal = lambda self: wx.ID_CANCEL
        for cls in (wx.MessageDialog, wx.FileDialog, wx.DirDialog, wx.TextEntryDialog, wx.SingleChoiceDialog):
            cls.ShowModal = lambda self: wx.ID_CANCEL
        from abaAcademy.gui.accessible import AccessibleDialog
        orig = AccessibleDialog.show_child
        AccessibleDialog.show_child = lambda self, dlg: (dlg.Destroy(), 0)[1]
        try:
            hub = hub_mod.HubDialog(None, academy, _Speech())
            for tab in CATALOG:
                for f in tab.features:
                    if f.handler.startswith("course:"):
                        continue
                    try:
                        hub._resolve(f.handler)(None)
                    except Exception:
                        failures.append(f"{f.label}: {traceback.format_exc(limit=3)}")
                    pump()
            hub.Destroy()
        finally:
            AccessibleDialog.show_child = orig
            logging.getLogger("aba").removeHandler(catcher)
        if os.environ.get("ABA_FUZZ_VERBOSE"):
            print("\n\n".join(failures), flush=True)
        self.assertGreater(len(screens), 100)
        self.assertEqual(failures, [], "\n\n".join(failures[:15]))


class _Speech:
    def __init__(self):
        self.lines = []

    def announce(self, text, **_):
        self.lines.append(str(text))

    def speak_line(self, text):
        self.lines.append(str(text))

    def interrupt(self):
        pass


def _walk(win):
    for c in win.GetChildren():
        yield c
        yield from _walk(c)


if __name__ == "__main__":
    unittest.main()
