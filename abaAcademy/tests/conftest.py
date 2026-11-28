# Build the Rawi helper for this platform so the diacritizer tests can run.
try:
    from abaAcademy.arabic_lab.rawi_build import ensure_host
    ensure_host()
except Exception:
    pass
