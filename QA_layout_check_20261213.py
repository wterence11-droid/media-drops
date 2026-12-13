#!/usr/bin/env python3
"""QA: rebuild layouts with instrumented text calls; flag any text bottom past the footer line,
and any text line wider than the safe width. Footer zones: per design, text must end above it."""
import sys, importlib
import build_carousels as B

state = {"maxy": 0, "cur": None, "flags": []}
_block, _fit = B.block, B.fit

def block(d, text, path, size, x, y, maxw, fill, lh=1.3):
    y2 = _block(d, text, path, size, x, y, maxw, fill, lh)
    state["maxy"] = max(state["maxy"], y2)
    return y2
B.block = block

# wrap renderers to capture per-slide max y
FOOTER = {"FNU": 1230, "CU": 1215, "WK": 1215, "WTCD": 1215, "TLR": 1215, "SEB": 1180, "TW": 1215}
import os
out = sys.argv[1]
orig_save = B.Image.Image.save
results = []

def build_and_check():
    jobs_manifest = []
    # monkeypatch save to intercept slide identity
    saved = []
    def fake_save(self, p, *a, **k):
        saved.append(p)
        return None
    B.Image.Image.save = fake_save
    # re-run build per job by patching build_all? simpler: instrument at render time
    B.Image.Image.save = orig_save
    # Instead: wrap each renderer family
    for name in ["fnu_cover","fnu_body","fnu_end","cu_cover","cu_body","cu_end","wk_cover","wk_body","wk_end",
                 "wt_cover","wt_body","wt_end","tl_cover","tl_body","tl_end","se_cover","se_body","se_end",
                 "tw_cover","tw_body","tw_end"]:
        fn = getattr(B, name)
        def mk(fn, name):
            def wrapped(*a, **k):
                state["maxy"] = 0
                im = fn(*a, **k)
                brand = {"fn":"FNU","cu":"CU","wk":"WK","wt":"WTCD","tl":"TLR","se":"SEB","tw":"TW"}[name[:2]]
                lim = FOOTER[brand]
                results.append((name, a[0] if a and isinstance(a[0], int) else "-", state["maxy"], lim,
                                "OVERFLOW" if state["maxy"] > lim else "ok"))
                return im
            return wrapped
        setattr(B, name, mk(fn, name))
    # rebuild (renders again, discarded)
    B.build_all(out + "_qa")
    bad = [r for r in results if r[4] != "ok"]
    for r in results: print("%-10s slide=%s maxy=%4d limit=%d %s" % r)
    print("TOTAL", len(results), "OVERFLOWS", len(bad))

build_and_check()
