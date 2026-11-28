# -*- coding: utf-8 -*-
"""
abaAcademy.arabic_lab.diacritizer
=================================

المشكِّل الآلي — adds the short vowels (tashkeel) to Arabic text with Rawi,
the neural diacritizer of Riad Assoum's Fasih voices (Rawi v3 by
TigreGotico, Apache-2.0, fine-tuned for Fasih), run in its own helper
process exactly as Fasih runs it; see arabic_lab/rawi.py. The harakat the
writer already typed are kept and the model fills in the rest.

This module also keeps the single worker thread on which the Qalsadi
analyser runs, because its dictionaries are SQLite connections tied to the
thread that opened them.
"""

from __future__ import annotations

import os
import sys
import threading
import warnings
from typing import Optional

_TP = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "thirdparty")
if _TP not in sys.path:
    sys.path.insert(0, _TP)



def _orjson_fallback() -> None:
    """pickledb (used by Qalsadi's optional cache) imports orjson. The
    portable build installs the real one; where it is missing, a stand-in
    with the two functions pickledb calls keeps Qalsadi working."""
    try:
        import orjson  # noqa: F401
    except Exception:
        import json
        import types
        m = types.ModuleType("orjson")
        m.dumps = lambda obj, *a, **k: json.dumps(obj, ensure_ascii=False).encode("utf-8")
        m.loads = lambda data, *a, **k: json.loads(data.decode("utf-8") if isinstance(data, bytes) else data)
        m.OPT_INDENT_2 = 0
        sys.modules["orjson"] = m
    _quiet_close()


def _quiet_close() -> None:
    """Several of Qalsadi's libraries close their SQLite connection in
    __del__, which at exit may run on another thread and print a harmless
    traceback; silence it."""
    import importlib
    for mod, cls in (("arramooz.arabicdictionary", "ArabicDictionary"), ("asmai.semdictionary", "SemanticDictionary"),
                     ("maskouk.collocationdictionary", "collocationDictionary")):
        try:
            c = getattr(importlib.import_module(mod), cls)
            if getattr(c, "_aba_quiet", False) or not hasattr(c, "__del__"):
                continue
            orig = c.__del__

            def _del(self, _orig=orig):
                try:
                    _orig(self)
                except Exception:
                    pass
            c.__del__ = _del
            c._aba_quiet = True
        except Exception:
            pass


_lock = threading.Lock()
# Qalsadi's dictionaries are SQLite connections, which may only be used by the
# thread that opened them, so every call runs on this one worker thread.
from concurrent.futures import ThreadPoolExecutor  # noqa: E402
_worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="qalsadi")


def available() -> bool:
    from . import barq, rawi
    return rawi.available() or barq.available()


def engine():
    """Start Rawi's helper (the model loads in about a second) and keep it."""
    from . import rawi
    e = rawi.engine()
    e.warm()
    return e


def preload() -> None:
    threading.Thread(target=lambda: _safe_warm(), daemon=True).start()


def _safe_warm() -> None:
    try:
        engine()
    except Exception:
        pass


ENGINES = [("rawi", "راوي، المشكِّل العصبي من فصيح"), ("barq", "برق، محرّك PlanetBlindTech السريع")]


def engines() -> list:
    """The diacritizers present in this build, as (key, Arabic name)."""
    from . import barq, rawi
    ok = {"rawi": rawi.available(), "barq": barq.available()}
    return [(k, n) for k, n in ENGINES if ok[k]]


def diacritize(text: str, keep_user_marks: bool = True, engine: str = "rawi") -> str:
    from . import barq, rawi
    if engine == "barq" and barq.available():
        return barq.diacritize(text, keep_user_marks=keep_user_marks)
    if rawi.available():
        if not keep_user_marks:
            text = rawi.strip(text)
        return rawi.diacritize(text, keep_user_marks=keep_user_marks)
    if barq.available():
        return barq.diacritize(text, keep_user_marks=keep_user_marks)
    raise RuntimeError("المشكِّل الآلي غير متاح في هذه النسخة.")
