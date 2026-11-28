# -*- coding: utf-8 -*-
"""Build rawi_host for Linux/macOS from thirdparty/rawi/rawi_host.c, for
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
    return out
