# -*- coding: utf-8 -*-
"""
abaAcademy.arabic_lab.rawi
==========================

راوي — the neural diacritizer of Fasih (Riad Assoum's Arabic voices for
NVDA): Rawi v3 by TigreGotico (Apache-2.0) fine-tuned for Fasih on modern
and classical Arabic, run exactly the way Fasih runs it, in its own small
helper program (rawi_host) so the academy never loads numpy or onnxruntime
into its own process. The helper starts on first use, every request has a
time limit, and a helper that hangs is killed and restarted.

The corrections around the model come from Fasih and ClaritySynth (also by
Riad Assoum): restoring hamzas the model's vocabulary lacks, the ـنا
pronoun ending, sentence-by-sentence context, and keeping every haraka the
writer typed while the model fills in the rest.
"""

from __future__ import annotations

import json
import os
import re
import struct
import subprocess
import sys
import threading
import unicodedata
from collections import OrderedDict
from typing import List, Optional

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(HERE, "thirdparty", "rawi")
MODEL = os.path.join(DIR, "rawi_fasih.onnx")
VOCAB = os.path.join(DIR, "vocab.json")

_DIAC_RE = re.compile(r"[\u064B-\u065F\u0670\u0640]|[\u0610-\u061A]|[\u06D6-\u06ED]")
USER_MARKS = set("\u064B\u064C\u064D\u064E\u064F\u0650\u0651\u0652\u0670")
_HAMZA_FORMS = "\u0621\u0622\u0623\u0624\u0625\u0626"
_HAMZA_BASE = {"\u0622": "\u0627", "\u0623": "\u0627", "\u0625": "\u0627", "\u0624": "\u0648", "\u0626": "\u064A"}


def host_paths():
    """(helper program, onnxruntime library) for this platform. On Windows
    both ship in thirdparty/rawi; elsewhere (development and tests) the
    helper can be built from rawi_host.c and pointed at with RAWI_HOST and
    RAWI_ORT_LIB."""
    if os.name == "nt":
        return os.path.join(DIR, "rawi_host.exe"), os.path.join(DIR, "onnxruntime.dll")
    exe = os.environ.get("RAWI_HOST", os.path.join(DIR, "rawi_host"))
    lib = os.environ.get("RAWI_ORT_LIB", "")
    if not lib:
        try:                                            # a pip-installed onnxruntime, if there is one
            import importlib.util
            spec = importlib.util.find_spec("onnxruntime")
            if spec and spec.origin:
                capi = os.path.join(os.path.dirname(spec.origin), "capi")
                for f in sorted(os.listdir(capi)):
                    if f.startswith("libonnxruntime.so"):
                        lib = os.path.join(capi, f)
                        break
        except Exception:
            lib = ""
    return exe, lib or "libonnxruntime.so"


def available() -> bool:
    exe, lib = host_paths()
    return os.path.exists(MODEL) and os.path.exists(exe) and (os.name != "nt" or os.path.exists(lib))


def strip(text: str) -> str:
    return _DIAC_RE.sub("", text)


# -- corrections around the model (from ClaritySynth's ar_tashkeel) ---------

def restore_hamza(original: str, diacritized: str) -> str:
    """Rawi's vocabulary has no composed hamza letters; put back each hamza
    the writer wrote, and drop any the model invented on a bare و or ي."""
    if not original or not diacritized:
        return diacritized
    orig_letters = [c for c in original if not ("\u064B" <= c <= "\u0652" or c == "\u0670")]
    out: List[str] = []
    oi = 0
    bare = False
    for ch in diacritized:
        if "\u064B" <= ch <= "\u0652" or ch == "\u0670":
            if not bare:
                out.append(ch)
            continue
        if ch in ("\u0654", "\u0655") and oi and orig_letters[oi - 1] in "\u0648\u064A\u0649":
            while out and ("\u064B" <= out[-1] <= "\u0652"):
                out.pop()
            bare = True
            continue
        if ch in ("\u0653", "\u0654", "\u0655"):
            continue
        bare = False
        if oi < len(orig_letters):
            o = orig_letters[oi]
            if o in _HAMZA_FORMS and (ch == _HAMZA_BASE.get(o) or ch == o):
                out.append(o)
            elif o in "\u0648\u064A\u0649" and ch in "\u0624\u0626":
                out.append(o)
                bare = True
            else:
                out.append(ch)
            oi += 1
        else:
            out.append(ch)
    res = unicodedata.normalize("NFC", "".join(out))
    res = re.sub("\u0623\u0650", "\u0623\u064E", res)
    res = re.sub("\u0625[\u064E\u064F]", "\u0625\u0650", res)
    res = re.sub("(\u0645\u0650?\u0626\u064E?)\u0651", "\\1", res)
    res = re.sub("(\u0645\u0650\u0626)\u0652(?=\u062A)", "\\1\u064E", res)
    res = re.sub("([\u0671\u0627]\u0644)\u064E(\u0627)(?=[\u0621-\u064A]\u0652)", "\\1\u0650\\2", res)
    return res


def fix_naa(original: str, diacritized: str) -> str:
    """A word ending in ـنا (بيتنا) must not come back as a tanween (بيتًا)."""
    NUN, ALIF, FATHA = "\u0646", "\u0627", "\u064E"
    TANWEENS = ("\u064B", "\u064C", "\u064D")

    def bare(s):
        return "".join(c for c in s if c not in USER_MARKS)

    def fix_word(o, d):
        if not bare(o).endswith(NUN + ALIF):
            return d
        chars = list(d)
        try:
            ai = len(chars) - 1 - chars[::-1].index(ALIF)
        except ValueError:
            return d
        tail = [c for c in chars[ai + 1:] if c not in USER_MARKS]
        j = ai - 1
        while j >= 0 and chars[j] in USER_MARKS:
            j -= 1
        if j < 0:
            return d
        if chars[j] != NUN:
            head = [c for c in chars[:j + 1] if c not in TANWEENS]
            return "".join(head) + NUN + FATHA + ALIF + "".join(tail)
        pre = [c for c in chars[:j] if c not in TANWEENS]
        return "".join(pre + [NUN, FATHA, ALIF] + tail)

    o_words, d_words = original.split(" "), diacritized.split(" ")
    if len(o_words) != len(d_words):
        return diacritized
    return " ".join(fix_word(o, d) for o, d in zip(o_words, d_words))


def _split_letters_marks(w):
    letters, marks = [], []
    for c in w:
        if c in USER_MARKS:
            if marks:
                marks[-1] += c
        else:
            letters.append(c)
            marks.append("")
    return letters, marks


def merge_user_marks(user_word: str, model_word: str) -> str:
    """The model's vowelling as the base, with the writer's own mark winning
    at every letter they marked (أُكلت + أَكَلَتْ → أُكَلَتْ)."""
    if not user_word or not model_word:
        return user_word
    if not any(c in USER_MARKS for c in user_word):
        return model_word

    def core(c):
        return ("\u0621" <= c <= "\u064A") or c in USER_MARKS
    s, e = 0, len(user_word)
    while s < e and not core(user_word[s]):
        s += 1
    while e > s and not core(user_word[e - 1]):
        e -= 1
    ul, um = _split_letters_marks(user_word[s:e])
    ml, mm = _split_letters_marks(model_word.strip())
    if not ul or ul != [c for c in ml if core(c) or True][:len(ml)] or len(ul) != len(ml):
        return user_word
    out = []
    for i, ch in enumerate(ul):
        out.append(ch)
        pick = um[i] or mm[i]
        if (pick and pick[0] in "\u064B\u064C\u064D" and um[i] and ch == "\u0627" and i > 0 and mm[i - 1]
                and mm[i - 1][0] in "\u064B\u064C\u064D"):
            pick = ""
        out.append(pick)
    return user_word[:s] + "".join(out) + user_word[e:]


# -- the helper process (from Fasih's rawi_client) --------------------------

class Rawi:
    TIMEOUT_FIRST = 8.0               # the model is still loading
    TIMEOUT = 3.0

    def __init__(self):
        with open(VOCAB, encoding="utf-8") as f:
            vocab = json.load(f)
        self.c2i = vocab["char_to_idx"]
        self.i2d = {v: k for k, v in vocab["diac_to_idx"].items()}
        self.unk = self.c2i.get("<UNK>", 1)
        self._proc: Optional[subprocess.Popen] = None
        self._lock = threading.Lock()
        self._fails = 0
        self._warm = False
        self._cache: "OrderedDict[str, str]" = OrderedDict()

    def _start(self):
        exe, lib = host_paths()
        flags = 0x08000000 if os.name == "nt" else 0          # CREATE_NO_WINDOW
        self._proc = subprocess.Popen([exe, lib, MODEL], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                      stderr=subprocess.DEVNULL, creationflags=flags, bufsize=0)

    def close(self):
        p, self._proc = self._proc, None
        self._warm = False
        if p is not None:
            try:
                p.kill()
                p.wait(1)
            except Exception:
                pass

    @staticmethod
    def _read(f, n):
        buf = b""
        while len(buf) < n:
            chunk = f.read(n - len(buf))
            if not chunk:
                raise EOFError
            buf += chunk
        return buf

    def _exchange(self, ids):
        box = {}
        proc = self._proc
        n = len(ids)

        def io():
            try:
                proc.stdin.write(struct.pack("<I%dq" % n, n, *ids))
                proc.stdin.flush()
                (m,) = struct.unpack("<I", self._read(proc.stdout, 4))
                if m != n:
                    return
                box["res"] = struct.unpack("<%di" % n, self._read(proc.stdout, 4 * n)) if n else ()
            except Exception:
                pass
        t = threading.Thread(target=io, daemon=True)
        t.start()
        t.join(self.TIMEOUT if self._warm else self.TIMEOUT_FIRST)
        if t.is_alive() or "res" not in box:
            self.close()
            return None
        return box["res"]

    def classes(self, ids):
        with self._lock:
            if self._proc is None or self._proc.poll() is not None:
                if self._fails >= 5:
                    return None
                try:
                    self._start()
                except Exception:
                    self._fails += 1
                    return None
            res = self._exchange(ids)
            if res is None:
                self._fails += 1
            else:
                self._fails = 0
                self._warm = True
            return res

    def warm(self) -> bool:
        return self.classes([]) is not None

    def __call__(self, text: str) -> str:
        """Vowel one Arabic run (a sentence or less)."""
        if not text or not text.strip():
            return text
        hit = self._cache.get(text)
        if hit is not None:
            self._cache.move_to_end(text)
            return hit
        bare = strip(unicodedata.normalize("NFD", text))
        if not bare:
            return text
        ids = [self.c2i.get(ch, self.c2i.get(unicodedata.normalize("NFC", ch), self.unk)) for ch in bare]
        cls = self.classes(ids)
        if cls is None:
            raise RuntimeError("تعذّر تشغيل راوي.")
        out = []
        for i, ch in enumerate(bare):
            out.append(ch)
            if i < len(cls) and cls[i]:
                out.append(self.i2d.get(int(cls[i]), ""))
        result = restore_hamza(text, "".join(out))
        if len(text) <= 200:
            self._cache[text] = result
            while len(self._cache) > 512:
                self._cache.popitem(last=False)
        return result


_engine: Optional[Rawi] = None
_engine_lock = threading.Lock()


def engine() -> Rawi:
    global _engine
    with _engine_lock:
        if _engine is None:
            if not available():
                raise RuntimeError("راوي غير موجود في هذه النسخة.")
            _engine = Rawi()
        return _engine


def _is_ar(ch: str) -> bool:
    return "\u0600" <= ch <= "\u06FF" or "\u0750" <= ch <= "\u077F" or "\uFB50" <= ch <= "\uFDFF" or \
        "\uFE70" <= ch <= "\uFEFF"


def split_sentences(text: str, limit: int = 600) -> List[str]:
    parts = re.split(r"([\.!\?؟\n]+[\"'\)\]]*\s*)", text)
    out, buf = [], ""
    for i, seg in enumerate(parts):
        buf += seg or ""
        if i % 2 == 1:
            out.append(buf)
            buf = ""
    if buf:
        out.append(buf)
    final = []
    for s in out:
        while len(s) > limit:
            cut = max(s.rfind("،", 0, limit), s.rfind(",", 0, limit), s.rfind(" ", 0, limit))
            cut = cut + 1 if cut > 0 else limit
            final.append(s[:cut])
            s = s[cut:]
        if s:
            final.append(s)
    return final


def diacritize(text: str, keep_user_marks: bool = True, is_cancelled=None) -> str:
    """Vowel all the Arabic in text, sentence by sentence, leaving everything
    else exactly as it was."""
    if not text or not any("\u0621" <= c <= "\u064A" for c in text):
        return text
    fn = engine()
    out = []
    for sent in split_sentences(text):
        if is_cancelled is not None and is_cancelled():
            out.append(sent)
            continue
        runs, cur, cur_ar = [], [], None
        for ch in sent:
            if ch.isspace():
                cur.append(ch)
                continue
            a = _is_ar(ch)
            if cur_ar is None or a == cur_ar:
                cur_ar = a if cur_ar is None else cur_ar
                cur.append(ch)
            else:
                runs.append((cur_ar, "".join(cur)))
                cur, cur_ar = [ch], a
        if cur:
            runs.append((bool(cur_ar), "".join(cur)))
        for is_ar, chunk in runs:
            letters = [c for c in chunk if "\u0621" <= c <= "\u064A"]
            if not is_ar or len(letters) <= 1:
                out.append(chunk)
                continue
            d = fix_naa(chunk, fn(chunk))
            if keep_user_marks:
                ow, dw = chunk.split(" "), d.split(" ")
                if len(ow) == len(dw):
                    d = " ".join(merge_user_marks(o, w) for o, w in zip(ow, dw))
            out.append(d)
    return "".join(out)


def shutdown():
    global _engine
    if _engine is not None:
        _engine.close()
        _engine = None
