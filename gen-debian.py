#!/usr/bin/env python3
"""gen-debian.py - TOOLS and debian/control from tools/: one binary package per tool.

Every tool of osmo-operator's tools/ gets its package operator-tool-<name> (name: lowercase,
without .py/.sh/.exp, '_' -> '-'). A .conf file goes with the tool of the same stem
(features.conf -> operator-tool-features).
  - a tool of tools/ here: the package installs it into /opt/GSM/operator-tools/tools;
  - a tool a module holds (ELSEWHERE, written by carte.py): the package installs nothing and
    depends on the module's package (osmo-banc-<module>, osmo-gtk), where the tool is.
Every tool is also a command in /usr/bin (bin/<name>, written here: a two-line script that runs the
tool where it is, so that it still finds its neighbours): osmo-<name>, or <name> when it already says
osmo. Not for: a .conf, a folder (kconfig, softsim), a library (_mode.sh), a tool of osmo-gtk or pmos (they
put their own commands in /usr/bin). ELSEWHERE-GTK (by hand): what osmo-gtk runs besides the tools of
osmo-operator (the checks of ss7, start.sh, launch.sh ...), and the commands the launchers of the
modules run that were heredocs in osmo-operator (osmo-claude, osmo-tutorial), packaged the same way.
The metapackage operator-tools wants all of them (Depends; Recommends for the tools whose
module is not in the PPA: NOT_IN_PPA below); operator-full selects them one by one.

Depends of a tool, found in its code:
  - its interpreter: python3, bash, expect;
  - its Python imports outside the standard library, mapped to Debian packages (MAP below);
    an import that is another tool here (osmo_gtk_style) -> that tool's package;
  - the other tools it calls: their file name in its code (tools/x.sh, $HERE/x.py, "x.py" ...);
  - deps-extra: one line « package: dep, dep », added by hand (what the code does not say).
Run it after changing tools/: ./gen-debian.py; assemble/ppa check that the output is up to date
(./gen-debian.py --check).
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(HERE, "tools")
MAP = {
    "gi": ["python3-gi", "gir1.2-gtk-3.0"], "cairo": ["python3-gi-cairo"], "numpy": ["python3-numpy"],
    "serial": ["python3-serial"], "yaml": ["python3-yaml"], "requests": ["python3-requests"],
    "PIL": ["python3-pil"], "dbus": ["python3-dbus"], "scipy": ["python3-scipy"],
    "pexpect": ["python3-pexpect"], "matplotlib": ["python3-matplotlib"], "usb": ["python3-usb"],
    "smartcard": ["python3-pyscard"], "websockets": ["python3-websockets"], "psutil": ["python3-psutil"],
    "kconfiglib": [], "menuconfig": [], "guiconfig": [],
}
STDLIB = set(sys.stdlib_module_names)
NOT_IN_PPA = {"osmo-banc-addition", "osmo-banc-calamares", "osmo-banc-pmos"}   # their debian/, not uploaded

SANS_BIN = {"kconfig", "softsim"}   # folders
OWN_BIN = {"osmo-gtk", "pmos"}       # they put their own commands in /usr/bin (debian/links): no second copy
INTERP = {".py": "python3 ", ".sh": "bash ", ".exp": "expect "}

def pkg(entry):
    stem = re.sub(r"\.(py|sh|exp|conf)$", "", entry).lstrip("_")
    return "operator-tool-" + stem.lower().replace("_", "-")

def commande(entry, module=None):
    """The name in /usr/bin, or None (see the docstring)."""
    if entry.endswith(".conf") or entry.startswith("_") or entry in SANS_BIN or module in OWN_BIN:
        return None
    n = re.sub(r"\.(py|sh|exp)$", "", entry).lower().replace("_", "-")
    return n if "osmo" in n else "osmo-" + n

def lanceur(nom, cible, paquet):
    ext = os.path.splitext(cible)[1]
    return (f"#!/bin/sh\n# {nom} - {paquet}: {cible} (written by operator-tools/gen-debian.py)\n"
            f"exec {INTERP.get(ext, '')}{cible} \"$@\"\n")

def lire(path):
    out = []
    for r, _, fs in os.walk(path) if os.path.isdir(path) else [(os.path.dirname(path), [], [os.path.basename(path)])]:
        for f in fs:
            try: out.append(open(os.path.join(r, f), encoding="utf-8", errors="replace").read())
            except OSError: pass
    return "\n".join(out)

def interprete(path):
    if os.path.isdir(path):
        firsts = [open(os.path.join(r, f), errors="replace").readline() for r, _, fs in os.walk(path) for f in fs]
    else:
        firsts = [open(path, errors="replace").readline()]
    d = set()
    for l in firsts:
        if l.startswith("#!"):
            if "python" in l: d.add("python3")
            elif "bash" in l or l.strip().endswith("/sh"): d.add("bash")
            elif "expect" in l: d.add("expect")
            elif "ruby" in l: d.add("ruby")
    if path.endswith(".py"): d.add("python3")
    if path.endswith(".sh"): d.add("bash")
    if path.endswith(".exp"): d.add("expect")
    return d

def description(path, nom):
    src = path if os.path.isfile(path) else None
    if src is None:
        for r, _, fs in os.walk(path):
            if fs: src = os.path.join(r, sorted(fs)[0]); break
    texte = open(src, errors="replace").read(4000) if src else ""
    for l in texte.splitlines()[1:40]:
        l = l.strip().lstrip("#").strip().strip('"').strip()
        l = re.sub(r"^[=\-]{3,}$", "", l)
        if len(l) > 15 and not l.startswith(("-*-", "coding", "SPDX", "Copyright")) and not re.fullmatch(r"[=\-~ ]+", l):
            l = re.sub(r"^" + re.escape(nom) + r"\s*[-:]\s*", "", l)
            return (l[:75] + "...") if len(l) > 78 else l
    return nom

entries = sorted(e for e in os.listdir(T) if e != "__pycache__")
outils = [e for e in entries if not e.endswith(".conf")]
confs = {re.sub(r"\.conf$", "", e): e for e in entries if e.endswith(".conf")}
modules_py = {re.sub(r"\.py$", "", e): e for e in outils if e.endswith(".py")}
extra = {}
if os.path.exists(os.path.join(HERE, "deps-extra")):
    for l in open(os.path.join(HERE, "deps-extra")):
        l = l.split("#")[0].strip()
        if ":" in l:
            p, d = l.split(":", 1); extra.setdefault(p.strip(), []).extend(x.strip() for x in d.split(",") if x.strip())

lignes, stanzas, inconnus = [], [], {}
bins = {}   # name in /usr/bin -> (package, target)
for e in outils:
    path = os.path.join(T, e); p = pkg(e); code = lire(path)
    c = commande(e)
    if c: bins[c] = (p, "/opt/GSM/operator-tools/tools/" + e)
    stem = re.sub(r"\.(py|sh|exp)$", "", e)
    fichiers = [e] + ([confs[stem]] if stem in confs else [])
    deps = set(interprete(path))
    for m in set(re.findall(r"^\s*(?:from|import)\s+([A-Za-z_][\w]*)", code, re.M)):
        if m in modules_py and modules_py[m] != e: deps.add(pkg(modules_py[m]))
        elif m in MAP: deps.update(MAP[m])
        elif m not in STDLIB: inconnus.setdefault(m, []).append(e)
    for autre in outils:
        if autre == e or autre in ("kconfig",): continue
        if re.search(r"(?<![\w.-])" + re.escape(autre) + r"(?![\w.-])", code): deps.add(pkg(autre))
    deps.update(extra.get(p, []))
    deps = sorted(deps)
    desc = description(path, stem)
    lignes.append(f"{p}\t{' '.join(fichiers)}{' /usr/bin/' + c if c else ''}\t{', '.join(deps)}\t{desc}")
    stanzas.append(
        f"Package: {p}\nArchitecture: all\nDepends: ${{misc:Depends}}{''.join(', ' + d for d in deps)}\n"
        f"Description: GSM bench tool: {stem}\n {desc}\n .\n Installed into /opt/GSM/operator-tools/tools/{e}."
        + (f"\n With {confs[stem]}." if stem in confs else "") + (f"\n The command: {c}." if c else "") + "\n")

brut = [l.rstrip("\n").split("\t") for f in ("ELSEWHERE", "ELSEWHERE-GTK")
        for l in open(os.path.join(HERE, f)) if l.strip() and not l.startswith("#")]
assert len({x[0] for x in brut}) == len(brut), "a tool twice in ELSEWHERE / ELSEWHERE-GTK"
souches = {re.sub(r"\.(py|sh|exp)$", "", x[0]) for x in brut if not x[0].endswith(".conf")}
# a .conf goes with the tool of the same stem (features.conf with features.sh): no package of its own
ailleurs = [tuple(x) for x in brut if not (x[0].endswith(".conf") and re.sub(r"\.conf$", "", x[0]) in souches)]
for t, m, mp, chemin in ailleurs:
    p = pkg(t); stem = re.sub(r"\.(py|sh|exp|conf)$", "", t)
    c = commande(t, m)
    if c:
        assert c not in bins, f"{c}: two tools, one command"
        bins[c] = (p, f"/opt/GSM/{m}/{chemin}")
    lignes.append(f"{p}\t-> {m}:{chemin}{' /usr/bin/' + c if c else ''}\t{mp}\t(held by the module {m})")
    stanzas.append(
        f"Package: {p}\nArchitecture: all\nDepends: ${{misc:Depends}}, {mp}\n"
        f"Description: GSM bench tool: {stem} (in the module {m})\n"
        f" Selects the tool {stem}, held by the module {m}: /opt/GSM/{m}/{chemin}.\n"
        + (f" Its command: {c} (it runs the module's file); the tool itself comes with {mp}.\n" if c
           else f" This package installs nothing itself; it depends on {mp}.\n"))
tous = [(pkg(e), "") for e in outils] + [(pkg(t), mp) for t, _, mp, _ in ailleurs]
dep_meta = [p for p, mp in tous if mp not in NOT_IN_PPA]
rec_meta = [p for p, mp in tous if mp in NOT_IN_PPA]

entete = """Source: operator-tools
Section: net
Priority: optional
Maintainer: bbaranoff <bastienbaranoff@hotmail.fr>
Build-Depends: debhelper-compat (= 13), python3
Standards-Version: 4.6.2
Homepage: https://github.com/bbaranoff/operator-tools
Rules-Requires-Root: no

Package: operator-tools
Architecture: all
Depends: ${misc:Depends},
""" + ",\n".join(" " + p for p in dep_meta) + """
Recommends:
""" + ",\n".join(" " + p for p in rec_meta) + """
Description: GSM bench: all the tools of osmo-operator
 Metapackage: every tool of osmo-operator's tools/, one package each
 (operator-tool-<name>), and what the osmo-gtk window runs. A tool held by a
 module comes with that module's package; the others are installed into
 /opt/GSM/operator-tools/tools. Each tool is a command in /usr/bin
 (osmo-<name>).
 operator-full selects them one by one: operator-full tools.

"""
control = entete + "\n".join(stanzas)
tools_txt = ("# TOOLS - generated by gen-debian.py from tools/ and ELSEWHERE: package, files (or -> module:path),\n# Depends, description\n"
             "# (edit deps-extra, not this file)\n" + "\n".join(lignes) + "\n")
installs = {pkg(e): [e] + ([confs[re.sub(r'\.(py|sh|exp)$', '', e)]] if re.sub(r'\.(py|sh|exp)$', '', e) in confs else []) for e in outils}

fichiers = {"TOOLS": tools_txt, "debian/control": control}
for p, fs in installs.items():
    fichiers[f"debian/{p}.install"] = "".join(f"tools/{f} opt/GSM/operator-tools/tools/\n" for f in fs)
for c, (p, cible) in sorted(bins.items()):
    fichiers[f"bin/{c}"] = lanceur(c, cible, p)
    fichiers[f"debian/{p}.install"] = fichiers.get(f"debian/{p}.install", "") + f"bin/{c} usr/bin/\n"
if "--check" in sys.argv:
    bad = [f for f, c in fichiers.items() if not os.path.exists(os.path.join(HERE, f)) or open(os.path.join(HERE, f)).read() != c]
    bad += [f"bin/{f} (extra)" for f in os.listdir(os.path.join(HERE, "bin")) if f"bin/{f}" not in fichiers] if os.path.isdir(os.path.join(HERE, "bin")) else []
    if bad: sys.exit("gen-debian.py: out of date: " + " ".join(bad[:5]) + " ... (run ./gen-debian.py)")
    sys.exit(0)
os.makedirs(os.path.join(HERE, "debian"), exist_ok=True)
for f in os.listdir(os.path.join(HERE, "debian")):
    if f.endswith(".install"): os.remove(os.path.join(HERE, "debian", f))
os.makedirs(os.path.join(HERE, "bin"), exist_ok=True)
for f in os.listdir(os.path.join(HERE, "bin")): os.remove(os.path.join(HERE, "bin", f))
for f, c in fichiers.items():
    open(os.path.join(HERE, f), "w").write(c)
    if f.startswith("bin/"): os.chmod(os.path.join(HERE, f), 0o755)
print(f"gen-debian.py: {len(outils)} tools here, {len(ailleurs)} in modules, {len(tous) + 1} packages, {len(bins)} commands in /usr/bin")
if inconnus:
    print("imports neither stdlib nor mapped (add to MAP or deps-extra):")
    for m, es in sorted(inconnus.items()): print(f"  {m}: {', '.join(sorted(set(es)))}")
