#!/usr/bin/env python3
"""fo-02: the BitEditor's JSON export, read back. Builds the editor in a throw-away copy, exports the three fonts, and compares
each with the BitFontMaker2 file it was once made from (fonts/*.json).    python3 -I tests/py_font_json_test.py"""
import json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); EDITOR = os.path.dirname(HERE)
bad = 0


def ck(what, ok):
    global bad
    bad += not ok
    print(("PASS " if ok else "FAIL ") + what)


with tempfile.TemporaryDirectory() as tmp:
    root = os.path.join(tmp, "LIB_BIT", "editor")
    shutil.copytree(EDITOR, root)
    shutil.copytree(os.path.join(os.path.dirname(EDITOR), "livecode"), os.path.join(tmp, "LIB_BIT", "livecode"))
    os.symlink(os.path.join(os.path.dirname(os.path.dirname(EDITOR)), "LIB_THEME"), os.path.join(tmp, "LIB_THEME"))
    out = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run_headless.py"), "--root", root,
                          os.path.join(HERE, "lc_font_json_test.txt")], capture_output=True, text=True)
    print(out.stdout + out.stderr)
    ck("the editor ran", out.returncode == 0)
    for name in ("Aquarius", "Base_001", "24_Seniors_Sigils"):
        old = json.load(open(os.path.join(EDITOR, "fonts", name + ".json"), encoding="utf-8"))
        new = json.load(open(os.path.join(root, "out_" + name + ".json"), encoding="utf-8"))
        want = {k: v for k, v in old.items() if k.isdigit() and int(k) < 256}       # .font.txt keeps 0 to 255
        ck(name + ": every glyph the same", {k: v for k, v in new.items() if k.isdigit()} == want)
        ck(name + ": the same settings", {k: v for k, v in new.items() if not k.isdigit()} == {k: v for k, v in old.items() if not k.lstrip("-").isdigit()})
    a = json.load(open(os.path.join(root, "out_Aquarius.json"))); b = json.load(open(os.path.join(root, "out_changed.json")))
    ck("a glyph changed on the board goes out, only that one", [k for k in a if a[k] != b[k]] == ["67"] and a["67"][0] ^ b["67"][0] == 1)
    cm = os.path.join(root, "python", "cellmap.py")
    os.rename(os.path.join(root, "out_Aquarius.json"), os.path.join(root, "fonts", "Aquarius.json"))
    subprocess.run([sys.executable, "-I", cm, "fonts"], check=True, capture_output=True)
    ck("cellmap.py reads it back: the same .font.txt", open(os.path.join(root, "fonts", "Aquarius.font.txt")).read()
       == open(os.path.join(EDITOR, "fonts", "Aquarius.font.txt")).read())
sys.exit(1 if bad else 0)
