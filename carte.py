#!/usr/bin/env python3
"""carte.py MODULES_DIR [OSMO_OPERATOR_TOOLS] - writes ELSEWHERE: where each tool of osmo-operator
lives now, when it is not in this repository's tools/.

MODULES_DIR holds a git clone of each module (github.com/bbaranoff/<module>), osmo-gtk included;
their files are searched by name, legacy/ included (build keeps the old tools there).
A line of ELSEWHERE: « tool  module  package  path-in-the-module ». A tool no module holds and
not in tools/ stops the script: it must go somewhere (a module, or tools/ here).
"""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
mods_dir = sys.argv[1]
oo = sys.argv[2] if len(sys.argv) > 2 else "/home/nirvana/osmo-operator/tools"
mine = set(os.listdir(os.path.join(HERE, "tools")))
tools = sorted(t for t in os.listdir(oo) if t != "__pycache__" and t not in mine)
where = {}
for m in sorted(os.listdir(mods_dir)):
    base = os.path.join(mods_dir, m); ctl = os.path.join(base, "debian", "control")
    if not os.path.isfile(ctl): continue
    pk = re.search(r"^Package:\s*(\S+)", open(ctl).read(), re.M).group(1)
    for r, ds, fs in os.walk(base):
        if "/.git" in r: continue
        for f in fs + ds:
            if f in tools and f not in where:
                where[f] = (m, pk, os.path.relpath(os.path.join(r, f), base))
manque = [t for t in tools if t not in where]
if manque: sys.exit("carte.py: held by no module and not in tools/: " + " ".join(manque))
with open(os.path.join(HERE, "ELSEWHERE"), "w") as f:
    f.write("# ELSEWHERE - written by carte.py: the tools of osmo-operator held by a module\n"
            "# tool  module  package  path-in-the-module\n")
    for t in tools: f.write("%s\t%s\t%s\t%s\n" % ((t,) + where[t]))
print("carte.py: %d tools elsewhere, %d here" % (len(tools), len(mine)))
