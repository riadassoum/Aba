# -*- coding: utf-8 -*-
"""Build rawi_host (and Barq's library) for Linux/macOS from thirdparty/rawi/rawi_host.c, for
development and tests (Windows uses the shipped rawi_host.exe). Sets
RAWI_HOST so arabic_lab.rawi finds it. Returns the path, or None."""

import os
import shutil
import subprocess
import tempfile


def ensure_host():
    if os.name == "nt" or os.environ.get("RAWI_HOST"):
        return os.environ.get("RAWI_HOST")
    from . import rawi
    src = os.path.join(rawi.DIR, "rawi_host.c")
    cc = shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    if not cc or not os.path.exists(src):
        return None
    out = os.path.join(tempfile.gettempdir(), "aba_rawi_host")
    if not os.path.exists(out) or os.path.getmtime(out) < os.path.getmtime(src):
        r = subprocess.run([cc, "-O2", "-w", "-o", out, src, "-ldl"], capture_output=True)
        if r.returncode:
            return None
    os.environ["RAWI_HOST"] = out
    _barq(cc)
    return out


def _barq(cc):
    from . import barq
    cxx = shutil.which("g++") or shutil.which("clang++")
    if os.environ.get("BARQ_LIB") or not cxx:
        return
    src = os.path.join(barq.DIR, "cpp")
    out = os.path.join(tempfile.gettempdir(), "aba_libtashkeel.so")
    if not os.path.exists(out):
        r = subprocess.run([cxx, "-std=c++17", "-O2", "-w", "-fPIC", "-shared", "-I" + os.path.join(src, "include"),
                            "-o", out, os.path.join(src, "src", "diacritizer.cpp"),
                            os.path.join(src, "src", "c_api.cpp")], capture_output=True)
        if r.returncode:
            return
    os.environ["BARQ_LIB"] = out
