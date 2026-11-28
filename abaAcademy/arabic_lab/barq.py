# -*- coding: utf-8 -*-
"""
abaAcademy.arabic_lab.barq
==========================

برق — PlanetBlindTech's tashkeel engine (C++, GNU GPL v3 or later), written
by Shamseddin and included in Fasih with his agreement: a word lexicon,
word n-grams, grammar rules and small decision trees, many times faster
than Rawi. Loaded in process through ctypes (one library and one model
file, no numpy), exactly as Fasih loads it; it never changes letters, only
adds marks. Offered beside Rawi in the diacritizer.
"""

from __future__ import annotations

import ctypes
import os
import threading
import unicodedata
from typing import Optional

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(HERE, "thirdparty", "barq")
MODEL = os.path.join(DIR, "tashkeel_engine.tash")


def lib_path() -> str:
    if os.name == "nt":
        return os.path.join(DIR, "tashkeel_engine.dll")
    return os.environ.get("BARQ_LIB", os.path.join(DIR, "libtashkeel.so"))


def available() -> bool:
    return os.path.exists(lib_path()) and os.path.exists(MODEL)


class Barq:
    def __init__(self):
        L = ctypes.CDLL(lib_path())
        L.tashkeel_create.restype = ctypes.c_void_p
        L.tashkeel_create.argtypes = [ctypes.c_char_p]
        L.tashkeel_diacritize.restype = ctypes.c_void_p
        L.tashkeel_diacritize.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t,
                                          ctypes.POINTER(ctypes.c_size_t)]
        L.tashkeel_free_str.argtypes = [ctypes.c_void_p]
        L.tashkeel_set_restore_spelling.argtypes = [ctypes.c_void_p, ctypes.c_int]
        h = L.tashkeel_create(MODEL.encode("utf-8"))
        if not h:
            raise RuntimeError("لم يُحمَّل نموذج برق.")
        L.tashkeel_set_restore_spelling(h, 0)
        self._L, self._h, self._lock = L, h, threading.Lock()

    def __call__(self, text: str) -> str:
        if not text.strip():
            return text
        b = text.encode("utf-8")
        n = ctypes.c_size_t()
        with self._lock:
            p = self._L.tashkeel_diacritize(self._h, b, len(b), ctypes.byref(n))
            if not p:
                return text
            try:
                return ctypes.string_at(p, n.value).decode("utf-8", "replace")
            finally:
                self._L.tashkeel_free_str(p)


_engine: Optional[Barq] = None
_lock = threading.Lock()


def engine() -> Barq:
    global _engine
    with _lock:
        if _engine is None:
            if not available():
                raise RuntimeError("برق غير موجود في هذه النسخة.")
            _engine = Barq()
        return _engine


def diacritize(text: str, keep_user_marks: bool = True) -> str:
    from . import rawi
    fn = engine()
    out = []
    for line in text.split("\n"):
        if not any("ء" <= c <= "ي" for c in line):
            out.append(line)
            continue
        d = fn(rawi.strip(line) if not keep_user_marks else line)
        if keep_user_marks:
            ow, dw = line.split(" "), d.split(" ")
            if len(ow) == len(dw):
                d = " ".join(rawi.merge_user_marks(o, w) for o, w in zip(ow, dw))
        out.append(unicodedata.normalize("NFC", d))
    return "\n".join(out)
