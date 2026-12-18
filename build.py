#!/usr/bin/env python3
"""Build the GS Paper II notes.

Sources (content/):
  u2.txt u3*.txt u4.txt u6.txt u7.txt  - unit notes in a small markup (see README)
  glossary.txt                         - terminology: "Term; alias | हिंदी | unit | English def :: Hindi def"
  pyqs.py   - previous-year questions (PYQS list)
  mcqs.py   - practice MCQs (MCQS) and one-liners (ONELINERS)

  ca/       - Current Affairs 2025-26 bank (meta.py + one file per section A–J)
  p1/       - GS Paper I: travellers' accounts & history books (ch*.txt notes, glossary.txt,
              meta.py = solved PYQs + one-liners, practice.py = practice MCQs)

Outputs (each Bilingual + English): GS_Paper2_Notes_*, GS_Paper2_Question_Bank_*, GS_Paper2_Current_Affairs_*,
GS_Paper1_Travellers_*
Every [[term]] becomes a link to the glossary; every glossary entry links back to
the sections that use it. Unknown terms, sections or PYQ numbers stop the build.
"""
import re, sys, pathlib, subprocess, runpy

ROOT = pathlib.Path(__file__).resolve().parent
C = ROOT / "content"
UNIT_FILES = ["u2.txt", "u3a.txt", "u3b.txt", "u3c.txt", "u4.txt", "u6.txt", "u7.txt"]
UNITS = {"ii": "u2", "iii": "u3", "iv": "u4", "vi": "u6", "vii": "u7"}
P1_FILES = ["p1/ch1-2.txt", "p1/ch3-4.txt", "p1/ch5-6.txt", "p1/ch7-8.txt"]   # Paper I: travellers & books
PLAN_FILES = ["plan/plan.txt"]                                                  # mains strategy + 60-day plan
PA_FILES = ["pa/a1-2.txt", "pa/a3-4.txt", "pa/a5-6.txt", "pa/a7-8.txt"]          # Paper I Part A: modern India & society
PB_FILES = ["pb/b1-2.txt", "pb/b3-4.txt", "pb/b5-6.txt"]                         # Paper I Part B: constitution & social justice
PC_FILES = ["pc/c1-2.txt", "pc/c3-4.txt", "pc/c5-6.txt"]                         # Paper I Part A: ancient & medieval India
PD_FILES = ["pd/g1-2.txt", "pd/g3-4.txt", "pd/g5-6.txt"]                         # Paper II Part A: gap-filler for points ii, iii, iv, vi, vii
PE_FILES = ["pe/e1-2.txt"]                                                       # Paper II Part A: predicted questions + last gaps
LEVEL = {1: ("LEVEL 1 · BEGINNER", "स्तर 1 · प्रारंभिक"),
         2: ("LEVEL 2 · INTERMEDIATE", "स्तर 2 · मध्यम"),
         3: ("LEVEL 3 · ADVANCED", "स्तर 3 · उन्नत")}
errors = []


PIPE = re.compile(r"\|(?![^\[]*\]\])")   # a "|" that is not inside [[term|text]]


def psplit(s, maxsplit=0):
    return PIPE.split(s, maxsplit=maxsplit)


def ppart(s):
    parts = psplit(s, 1)
    return (parts[0], "|", parts[1]) if len(parts) == 2 else (parts[0], "", "")


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


# ------------------------------------------------------------------ glossary
GL, ALIAS = {}, {}
for _gfile, _doc, _pfx in [("glossary.txt", "p2", "g-"), ("p1/glossary.txt", "p1", "t-")]:
    for i, line in enumerate((C / _gfile).read_text(encoding="utf-8").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        try:
            names, hi, unit, defs = [x.strip() for x in line.split("|", 3)]
            en, hd = [x.strip() for x in defs.split("::", 1)]
        except ValueError:
            errors.append(f"{_gfile}:{i}: malformed line")
            continue
        nl = [n.strip() for n in names.split(";") if n.strip()]
        key = _pfx + slug(nl[0])
        if key in GL:
            errors.append(f"{_gfile}:{i}: duplicate term {nl[0]}")
        GL[key] = dict(term=nl[0], aliases=nl[1:], hi=hi, unit=unit, en=en, hd=hd, refs=[], doc=_doc)
        for n in nl:
            if n.lower() in ALIAS and ALIAS[n.lower()] != key:
                errors.append(f"{_gfile}:{i}: alias '{n}' already used")
            ALIAS[n.lower()] = key

PYQS = runpy.run_path(str(C / "pyqs.py"))["PYQS"]
_m = runpy.run_path(str(C / "mcqs.py"))
MCQS, ONELINERS = _m["MCQS"], _m["ONELINERS"]
PYQ_NUMS = {q["n"] for q in PYQS}
_p1 = runpy.run_path(str(C / "p1" / "meta.py"))
TQ, P1_ONELINERS = _p1["TQ"], _p1["ONELINERS"]          # Paper I: solved traveller/book PYQs, one-liners
TQ_NUMS = {q["n"] for q in TQ}

# ------------------------------------------------------------------ pass 1: sections
SECTIONS = {}          # "iii-F" -> dict(unit, code, en, hi)
UNIT_META = {}         # "iii" -> dict
UNIT_SECS = {}         # "iii" -> [sec ids]
cur = None
DOC_OF = {**{f: "p2" for f in UNIT_FILES}, **{f: "p1" for f in P1_FILES}, **{f: "p3" for f in PLAN_FILES},
          **{f: "pa" for f in PA_FILES}, **{f: "pb" for f in PB_FILES}, **{f: "pc" for f in PC_FILES}, **{f: "pd" for f in PD_FILES}, **{f: "pe" for f in PE_FILES}}
for fn in UNIT_FILES + P1_FILES + PLAN_FILES + PA_FILES + PB_FILES + PC_FILES + PD_FILES + PE_FILES:
    for line in (C / fn).read_text(encoding="utf-8").splitlines():
        if line.startswith("@unit "):
            uid, cls, en, hi, syl = [x.strip() for x in line[6:].split("|", 4)]
            cur = uid
            UNIT_META[uid] = dict(cls=cls, en=en, hi=hi, syl=syl, doc=DOC_OF[fn])
            UNIT_SECS.setdefault(uid, [])
        elif line.startswith("@section "):
            code, en, hi = [x.strip() for x in line[9:].split("|", 2)]
            sid = f"{cur}-{code}"
            SECTIONS[sid] = dict(unit=cur, code=code, en=en, hi=hi)
            UNIT_SECS[cur].append(sid)
P2U = [u for u, m in UNIT_META.items() if m["doc"] == "p2"]    # Paper II units (ii, iii, …)
P1U = [u for u, m in UNIT_META.items() if m["doc"] == "p1"]    # Paper I chapters (T1, T2, …)
P3U = [u for u, m in UNIT_META.items() if m["doc"] == "p3"]    # plan parts (S1, S2, …)
PAU = [u for u, m in UNIT_META.items() if m["doc"] == "pa"]    # Paper I Part A chapters (A1, …)
PBU = [u for u, m in UNIT_META.items() if m["doc"] == "pb"]    # Paper I Part B chapters (B1, …)
PCU = [u for u, m in UNIT_META.items() if m["doc"] == "pc"]    # Paper I ancient & medieval chapters (C1, …)
PDU = [u for u, m in UNIT_META.items() if m["doc"] == "pd"]    # Paper II gap-filler chapters (G1, …)
PEU = [u for u, m in UNIT_META.items() if m["doc"] == "pe"]    # Paper II predictions chapters (E1, E2)

# ------------------------------------------------------------------ question bank (100 per unit)
sys.path.insert(0, str(C / "qbank"))
from qhelpers import Q as _Q  # noqa: E402
from collections import Counter  # noqa: E402

BANK = {u: [] for u in UNITS}
for _q, _sec in zip(MCQS, _m["MCQ_SECS"]):     # the original practice MCQs, re-shuffled like the rest
    _wrong = [o for k, o in enumerate(_q["opts"]) if k != _q["ci"]]
    BANK[_q["unit"]].append(_Q(_q["level"], _sec, _q["qe"], _q["qh"], _q["opts"][_q["ci"]], _wrong, _q["we"], _q["wh"]))
for _u in UNITS:
    BANK[_u] += runpy.run_path(str(C / "qbank" / f"{_u}.py"))["QUESTIONS"]
    _order = {sid: i for i, sid in enumerate(UNIT_SECS.get(_u, []))}
    BANK[_u] = [q for _, q in sorted(enumerate(BANK[_u]), key=lambda t: (t[1]["level"], _order.get(t[1]["sec"], 99), t[0]))]
    if len(BANK[_u]) != 100:
        errors.append(f"question bank unit {_u}: {len(BANK[_u])} questions (expected 100)")
    for q in BANK[_u]:
        if q["sec"] not in SECTIONS:
            errors.append(f"question bank unit {_u}: unknown section {q['sec']} in '{q['qe'][:40]}'")
    _seen = Counter(q["qe"] for q in BANK[_u])
    errors += [f"duplicate question in {_u}: {t[:50]}" for t, c in _seen.items() if c > 1]

# ------------------------------------------------------------------ current affairs bank (2025-26)
sys.path.insert(0, str(C / "ca"))
_meta = runpy.run_path(str(C / "ca" / "meta.py"))
CA_SECS, CA_PYQS, CA_WATCH = _meta["CA_SECS"], _meta["CA_PYQS"], _meta["WATCH"]
CA = {}
for _code, _file, *_rest in CA_SECS:
    _qs = runpy.run_path(str(C / "ca" / f"{_file}.py"))["QUESTIONS"]
    errors += [f"CA {_file}: question in wrong section {q['sec']}: {q['qe'][:40]}" for q in _qs if q["sec"] != _code]
    errors += [f"CA {_file}: missing date: {q['qe'][:40]}" for q in _qs if not q.get("when")]
    CA[_code] = [q for _, q in sorted(enumerate(_qs), key=lambda t: (t[1]["level"], t[0]))]
_seen = Counter(q["qe"] for _v in CA.values() for q in _v)
errors += [f"duplicate CA question: {t[:50]}" for t, c in _seen.items() if c > 1]

# ------------------------------------------------------------------ Paper I practice MCQs (travellers & books)
P1Q = runpy.run_path(str(C / "p1" / "practice.py"))["QUESTIONS"]
errors += [f"p1 practice: unknown section {q['sec']}: {q['qe'][:40]}" for q in P1Q if q["sec"] not in SECTIONS or not q["sec"].startswith("T")]
_ch = {u: i for i, u in enumerate(P1U)}
P1Q = [q for _, q in sorted(enumerate(P1Q), key=lambda t: (_ch.get(t[1]["sec"].split("-")[0], 99), t[1]["level"], t[0]))]
_seen = Counter(q["qe"] for q in P1Q)
errors += [f"duplicate p1 practice question: {t[:50]}" for t, c in _seen.items() if c > 1]


HI_GLOSS = re.compile(r" · [^·]*[\u0900-\u097F][^·]*$")


def _load_qs(path, units, prefix):
    m = runpy.run_path(str(path))
    qs = m["QUESTIONS"]
    for q in qs:   # if only some options carry a " · हिंदी" gloss (usually just the right one), drop them all so the answer is not given away
        if q["kind"] == "mcq":
            has = [bool(HI_GLOSS.search(o)) for o in q["opts"]]
            if any(has) and not all(has):
                q["opts"] = [HI_GLOSS.sub("", o) for o in q["opts"]]
    bad = [q for q in qs if q["sec"] not in SECTIONS or not q["sec"].startswith(prefix)]
    errors.extend(f"{path.name}: unknown section {q['sec']}: {q['qe'][:40]}" for q in bad)
    order = {u: i for i, u in enumerate(units)}
    qs = [q for _, q in sorted(enumerate(qs), key=lambda t: (order.get(t[1]["sec"].split("-")[0], 99), t[1]["level"], t[0]))]
    errors.extend(f"duplicate question in {path.name}: {t[:50]}" for t, c in Counter(q["qe"] for q in qs).items() if c > 1)
    return qs, m.get("ONELINERS", []), m.get("PYQ_NOTES", [])


PAQ, PA_ONE, PA_PYQ = _load_qs(C / "pa" / "practice.py", PAU, "A")
PBQ, PB_ONE, PB_PYQ = _load_qs(C / "pb" / "practice.py", PBU, "B")
PCQ, PC_ONE, PC_PYQ = _load_qs(C / "pc" / "practice.py", PCU, "C")
PDQ, PD_ONE, PD_PYQ = _load_qs(C / "pd" / "practice.py", PDU, "G")
PEQ, PE_ONE, PE_PYQ = _load_qs(C / "pe" / "practice.py", PEU, "E")
DOC_Q = {"p1": P1Q, "pa": PAQ, "pb": PBQ, "pc": PCQ, "pd": PDQ, "pe": PEQ}

CTX = {"anchor": None, "label": None, "doc": "p2"}   # doc: which paper's glossary [[terms]] may link to
LINKS = {"on": True}   # False while rendering the separate Question Bank PDF (no glossary/sections inside it)


def seclink(sid, full=False):
    s = SECTIONS.get(sid)
    if not s:
        errors.append(f"unknown section {{{{sec:{sid}}}}} in {CTX['anchor']}")
        return sid
    label = f"{s['unit']}-{s['code']}" + (f" {s['en']}" if full else "")
    if not LINKS["on"]:
        return f'<span class="secref">§ {label}</span>'
    return f'<a class="secref" href="#s-{sid}">§ {label}</a>'


ITALIC = re.compile(r"(?<![\w*])\*(?=\S)([^*\[\]]+?)(?<=\S)\*(?![\w*])")
AUTO_HI = re.compile(r" · ([^<>·|]*[\u0900-\u097F][^<>·|]*)")


def inline(t, record=True):
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = ITALIC.sub(r"<i>\1</i>", t)

    def term(m):
        name, _, shown = m.group(1).partition("|")
        key = ALIAS.get(name.strip().lower())
        if not key:
            errors.append(f"unknown term [[{name}]] near {CTX['anchor']}")
            return shown or name
        if not LINKS["on"]:
            return shown or name.strip()
        if GL[key]["doc"] != CTX["doc"]:
            errors.append(f"[[{name}]] is in the other paper's glossary (near {CTX['anchor']})")
        if record and CTX["anchor"]:
            ref = (CTX["anchor"], CTX["label"])
            if ref not in GL[key]["refs"]:
                GL[key]["refs"].append(ref)
        return f'<a class="term" href="#{key}">{shown or name.strip()}</a>'

    t = re.sub(r"\[\[(.+?)\]\]", term, t)

    def pyq(m):
        n = int(m.group(1))
        if n not in PYQ_NUMS:
            errors.append(f"unknown PYQ {n} near {CTX['anchor']}")
        if not LINKS["on"]:
            return f'<span class="pyqref">PYQ {n}</span>'
        return f'<a class="pyqref" href="#pyq-{n}">PYQ {n}</a>'

    t = re.sub(r"\{\{pyq:(\d+)\}\}", pyq, t)

    def tq(m):
        n = int(m.group(1))
        if n not in TQ_NUMS:
            errors.append(f"unknown Paper I PYQ {n} near {CTX['anchor']}")
        if not LINKS["on"]:
            return f'<span class="pyqref">PYQ {n}</span>'
        return f'<a class="pyqref" href="#tq-{n}">PYQ {n}</a>'

    t = re.sub(r"\{\{tq:(\d+)\}\}", tq, t)
    t = re.sub(r"\{\{sec:([\w-]+)\}\}", lambda m: seclink(m.group(1)), t)
    # "English · हिंदी" without "::" → Hindi part hidden in the English-only edition
    t = AUTO_HI.sub(lambda m: f' <span class="hi">· {m.group(1)}</span>', t)
    return t


def bi(text, tag="span"):
    en, _, hi = text.partition("::")
    out = f'<{tag} class="en">{inline(en.strip())}</{tag}>'
    if hi.strip():
        out += f'<{tag} class="hi">{inline(hi.strip())}</{tag}>'
    return out


def cell(text):
    en, _, hi = text.partition("::")
    out = inline(en.strip())
    if hi.strip():
        out += f'<span class="hi">{inline(hi.strip())}</span>'
    return out


def level_pill(n):
    return f'<span class="tagl l{n}">L{n}</span>'


def qcard(q, num_label, anchor=None):
    """Render an MCQ / PYQ card. q: dict with qe,qh,opts,ans/ci,we,wh,unit,level,read,terms."""
    aid = f' id="{anchor}"' if anchor else ""
    tag = f'<span class="tagu t{UNITS[q["unit"]][1:]}">{q["unit"]}{(" · " + q["topic"]) if q.get("topic") else ""}</span>'
    lv = level_pill(q["level"]) if q.get("level") else ""
    opts = ""
    if q.get("opts"):
        opts = '<div class="opts">' + "".join(
            f"<span>({'ABCD'[k]}) {inline(o)}</span>" for k, o in enumerate(q["opts"])) + "</div>"
    if "ci" in q:
        ans = f"({'ABCD'[q['ci']]}) {inline(q['opts'][q['ci']])}"
    else:
        ans = inline(q["ans"])
    why = ""
    if q.get("we"):
        why = f'<div class="why">{inline(q["we"])}' + (f'<span class="hi">{inline(q["wh"])}</span>' if q.get("wh") else "") + "</div>"
    read = ""
    if q.get("read"):
        read = '<div class="read"><span class="small">Read <span class="hi">· पढ़ें</span>:</span>' + "".join(seclink(s, True) for s in q["read"]) + "</div>"
    return (f'<div class="q"{aid}><div class="meta"><span class="num">{num_label}</span>{tag}{lv}</div>'
            f'<div class="qe">{inline(q["qe"])}</div><div class="qh hi">{inline(q["qh"])}</div>{opts}'
            f'<div class="ans">✔ <b class="k">{ans}</b></div>{why}{read}</div>\n')


# ------------------------------------------------------------------ pass 2: render units
def unit_end(uid):
    """PYQ chips + practice MCQs for a unit."""
    out = []
    pq = [q for q in PYQS if q["unit"] == uid]
    if pq:
        out.append('<h3 class="t"><span class="code">★</span>PYQs from this unit <span class="hi">· इस इकाई से आए प्रश्न</span></h3>')
        out.append('<div class="asked">' + "".join(f'<a class="pyqref" href="#pyq-{q["n"]}">PYQ {q["n"]} · {q["topic"]}</a>' for q in pq) + "</div>")
    n = len(BANK.get(uid, []))
    out.append(f'<div class="box tip"><span class="lbl">Practice <span class="hi">· अभ्यास</span></span>'
               f'<p class="en"><b>{n} practice questions</b> on this unit (Beginner → Advanced, with answer key and explanations) are in the separate <b>Question Bank</b> PDF, Unit {uid}.</p>'
               f'<p class="hi">इस इकाई के <b>{n} अभ्यास प्रश्न</b> (उत्तर कुंजी व व्याख्या सहित) अलग <b>प्रश्न बैंक</b> PDF में, इकाई {uid}।</p></div>')
    return "\n".join(out)


def render_units(files=UNIT_FILES, doc="p2"):
    out, cur_unit = [], None
    ue = {"p2": unit_end}.get(doc, lambda _u: "")
    st = dict(ul=False, table=False, box=False, cards=False, card=False)

    def close_ul():
        if st["ul"]:
            out.append("</ul>")
            st["ul"] = False

    def close_card():
        if st["card"]:
            out.append("</div>")
            st["card"] = False

    for fn in files:
        for ln, raw in enumerate((C / fn).read_text(encoding="utf-8").splitlines(), 1):
            line = raw.strip()
            where = f"{fn}:{ln}"
            if not line or line.startswith("#"):
                close_ul()
                continue
            try:
                if line.startswith("@unit "):
                    close_ul()
                    if cur_unit:
                        out.append(ue(cur_unit) + "</section>")
                    uid = line[6:].split("|")[0].strip()
                    cur_unit, m = uid, UNIT_META[uid]
                    CTX["anchor"], CTX["label"] = f"u-{uid}", f"Unit {uid}"
                    syl_en, _, syl_hi = m["syl"].partition("::")
                    _ch = f'CHAPTER {uid[1:]} <span class="hi" style="display:inline;font-size:inherit">· अध्याय {uid[1:]}</span>'
                    lab = {"p1": _ch, "pa": _ch, "pb": _ch, "pc": _ch, "pd": _ch, "pe": _ch,
                           "p3": f'PART {uid[1:]} <span class="hi" style="display:inline;font-size:inherit">· भाग {uid[1:]}</span>'}.get(
                        doc, f'POINT {uid} <span class="hi" style="display:inline;font-size:inherit">· बिंदु {uid}</span>')
                    out.append(f'<section class="page-break {m["cls"]}" id="u-{uid}">'
                               f'<div class="unit"><div class="no">{lab}</div><h2>{m["en"]}</h2>'
                               f'<span class="hi">{m["hi"]}</span><div class="syl">{inline(syl_en.strip())}'
                               + (f' <span class="hi">· {inline(syl_hi.strip())}</span>' if syl_hi.strip() else "") + "</div></div>")
                    out.append('<div class="minitoc">' + "".join(
                        f'<a href="#s-{s}">{SECTIONS[s]["code"]} · {SECTIONS[s]["en"]}</a>' for s in UNIT_SECS[uid]) + "</div>")
                    if doc in DOC_Q:
                        out.append(unit_top_p1(uid, doc))
                elif line.startswith("@section "):
                    close_ul()
                    code = line[9:].split("|")[0].strip()
                    sid = f"{cur_unit}-{code}"
                    s = SECTIONS[sid]
                    CTX["anchor"], CTX["label"] = f"s-{sid}", f"{cur_unit}-{code}"
                    out.append(f'<h3 class="t" id="s-{sid}"><span class="code">{code}</span>{s["en"]} <span class="hi">· {s["hi"]}</span></h3>')
                elif line.startswith("@level "):
                    close_ul()
                    n = int(line[7:].strip())
                    en, hi = LEVEL[n]
                    out.append(f'<div class="lvl l{n}"><span class="pill">{en}</span><span class="hi">{hi}</span><span class="bar"></span></div>')
                elif line.startswith("@h "):
                    close_ul()
                    en, _, hi = ppart(line[3:])
                    out.append(f'<h4 class="s">{inline(en.strip())}' + (f' <span class="hi">· {inline(hi.strip())}</span>' if hi.strip() else "") + "</h4>")
                elif line.startswith("@p "):
                    close_ul()
                    out.append(f'<div class="bi">{bi(line[3:])}</div>')
                elif line.startswith("@note "):
                    close_ul()
                    out.append(f'<p class="note">{cell(line[6:])}</p>')
                elif line.startswith("@formula "):
                    close_ul()
                    out.append(f'<div class="formula">{inline(line[9:])}</div>')
                elif line.startswith("@pyq "):
                    close_ul()
                    nums = [int(x) for x in re.split(r"[ ,]+", line[5:].strip()) if x]
                    out.append('<div class="asked"><span class="lab">ASKED <span class="hi">· पूछा गया</span></span>' + "".join(inline(f"{{{{pyq:{n}}}}}") for n in nums) + "</div>")
                elif line.startswith("@tq "):
                    close_ul()
                    nums = [int(x) for x in re.split(r"[ ,]+", line[4:].strip()) if x]
                    out.append('<div class="asked"><span class="lab">ASKED <span class="hi">· पूछा गया</span></span>' + "".join(inline(f"{{{{tq:{n}}}}}") for n in nums) + "</div>")
                elif line.startswith("@box "):
                    close_ul()
                    kind, _, label = ppart(line[5:])
                    out.append(f'<div class="box {kind.strip()}"><span class="lbl">{inline(label.strip())}</span>')
                    st["box"] = True
                elif line == "@endbox":
                    close_ul()
                    out.append("</div>")
                    st["box"] = False
                elif line.startswith("@table "):
                    close_ul()
                    heads = [h.strip() for h in psplit(line[7:])]
                    out.append("<table><tr>" + "".join(f"<th>{cell(h)}</th>" for h in heads) + "</tr>")
                    st["table"] = True
                elif line == "@endtable":
                    out.append("</table>")
                    st["table"] = False
                elif line.startswith("|"):
                    cells = [c.strip() for c in psplit(line.strip().strip("|"))]
                    out.append("<tr>" + "".join(f"<td>{cell(c)}</td>" for c in cells) + "</tr>")
                elif line == "@cards":
                    close_ul()
                    out.append('<div class="cards">')
                    st["cards"] = True
                elif line.startswith("@card "):
                    close_ul()
                    close_card()
                    en, _, hi = ppart(line[6:])
                    out.append(f'<div class="mini"><h5>{inline(en.strip())}' + (f' <span class="hi">· {hi.strip()}</span>' if hi.strip() else "") + "</h5>")
                    st["card"] = True
                elif line == "@endcards":
                    close_card()
                    out.append("</div>")
                    st["cards"] = False
                elif line.startswith("- "):
                    if st["card"]:
                        out.append(bi(line[2:], "p"))
                    else:
                        if not st["ul"]:
                            out.append('<ul class="bl">')
                            st["ul"] = True
                        out.append(f"<li>{bi(line[2:])}</li>")
                else:
                    errors.append(f"{where}: unrecognised line: {line[:60]}")
            except Exception as e:  # noqa
                errors.append(f"{where}: {e!r}")
        close_ul()
    out.append(ue(cur_unit) + "</section>")
    return "\n".join(out)


# ------------------------------------------------------------------ front matter
def front():
    unit_rows = "".join(
        f'<div class="row"><span class="pill" style="background:var(--{UNIT_META[u]["cls"]})">{u}</span><div>'
        f'<a href="#u-{u}"><b>{UNIT_META[u]["en"]}</b></a><br><span class="hi">{UNIT_META[u]["hi"]}</span>'
        f'<div class="secs">' + "".join(f'<a href="#s-{s}"><b>{SECTIONS[s]["code"]}</b> {SECTIONS[s]["en"]}</a>' for s in UNIT_SECS[u]) + "</div></div></div>"
        for u in P2U)
    counts = {u: sum(1 for q in PYQS if q["unit"] == u) for u in P2U}
    pyq_rows = "".join(
        f'<tr><td><b>{u}</b> {UNIT_META[u]["en"]}</td><td>' + " ".join(
            f'<a class="pyqref" href="#pyq-{q["n"]}">{q["n"]} · {q["topic"]}</a>' for q in PYQS if q["unit"] == u)
        + f"</td><td>{counts[u]}</td></tr>" for u in P2U)
    return f"""
<section class="cover">
  <div><span class="tag">GENERAL STUDIES · PAPER II · PART "A" &nbsp;|&nbsp; <span class="hi">सामान्य अध्ययन · प्रश्नपत्र II · भाग "क"</span></span></div>
  <h1>Science, Technology, Environment &amp; Energy <span class="hi">विज्ञान, प्रौद्योगिकी, पर्यावरण एवं ऊर्जा</span></h1>
  <div class="sub">Complete notes for syllabus points ii, iii, iv, vi &amp; vii. Every topic goes Beginner → Intermediate → Advanced, built from the previous-year paper.<br>
    <span class="hi">बिंदु ii, iii, iv, vi व vii के संपूर्ण नोट्स। हर टॉपिक प्रारंभिक → मध्यम → उन्नत, पिछले वर्ष के प्रश्नपत्र पर आधारित।</span></div>
  <div class="levels-strip"><div style="background:var(--l1)">L1 · Beginner <span class="hi">प्रारंभिक</span></div><div style="background:var(--l2)">L2 · Intermediate <span class="hi">मध्यम</span></div><div style="background:var(--l3)">L3 · Advanced <span class="hi">उन्नत</span></div></div>
  <div class="chips">
    <div class="chip"><b>{len(PYQS)} PYQs solved</b>each linked to the section that teaches it<br><span class="hi">हर प्रश्न उसके टॉपिक से जुड़ा</span></div>
    <div class="chip"><b>{sum(len(v) for v in BANK.values())}-question bank</b>100 per unit, in a separate PDF<br><span class="hi">प्रति इकाई 100, अलग PDF में</span></div>
    <div class="chip"><b>{sum(1 for g in GL.values() if g["doc"] == "p2")} glossary terms</b>every underlined word is clickable<br><span class="hi">हर रेखांकित शब्द पर क्लिक करें</span></div>
    <div class="chip"><b>{len(ONELINERS)} one-liners</b>for the last day<br><span class="hi">अंतिम दिन के लिए</span></div>
  </div>
  <div class="foot"><span>Made for Ashu Bhaiya · <span class="hi">आशु भैया के लिए</span></span><span>Updated: Nov 2026</span></div>
</section>

<section class="page-break u0">
  <div class="unit" style="background:#334155"><div class="no">START HERE · <span class="hi" style="display:inline;font-size:10pt">शुरुआत यहाँ से</span></div><h2>How to use these notes</h2><span class="hi">इन नोट्स का उपयोग कैसे करें</span></div>
  <ul class="bl">
    <li><span class="en"><b>Three passes.</b> Pass 1: read only the green <b>Level 1</b> blocks of every unit. Pass 2: add the amber <b>Level 2</b> blocks. Pass 3: red <b>Level 3</b> blocks + all PYQs. Then test yourself with the 100 questions per unit in the Question Bank PDF.</span>
        <span class="hi"><b>तीन चरण।</b> पहला: हर इकाई के केवल हरे <b>स्तर 1</b> भाग। दूसरा: पीले <b>स्तर 2</b> भाग। तीसरा: लाल <b>स्तर 3</b> भाग + सभी PYQ। फिर प्रश्न बैंक PDF के प्रति इकाई 100 प्रश्नों से अभ्यास करें।</span></li>
    <li><span class="en"><b>Underlined words</b> are glossary terms. Click to read the definition, then click a <b>§</b> chip in the glossary to come back. In print, look the term up in the alphabetical glossary at the end.</span>
        <span class="hi"><b>रेखांकित शब्द</b> शब्दावली में हैं। क्लिक करें, परिभाषा पढ़ें, फिर <b>§</b> चिह्न पर क्लिक कर वापस आएँ। प्रिंट में अंत की वर्णानुक्रम शब्दावली देखें।</span></li>
    <li><span class="en"><b>§ chips</b> (like § iii-F) link to the one place where a fact is explained, so nothing is written twice. <b>PYQ chips</b> show where the paper has already asked from.</span>
        <span class="hi"><b>§ चिह्न</b> (जैसे § iii-F) उस एक स्थान से जोड़ते हैं जहाँ तथ्य समझाया गया है, इसलिए कुछ दोहराया नहीं गया। <b>PYQ चिह्न</b> बताते हैं कि प्रश्नपत्र में यहाँ से पूछा जा चुका है।</span></li>
    <li><span class="en"><b>Boxes:</b> yellow = exam tip · purple = memory trick · red = common trap · blue = current affairs · unit colour = PYQ angle.</span>
        <span class="hi"><b>बॉक्स:</b> पीला = परीक्षा टिप · बैंगनी = याद करने की ट्रिक · लाल = आम गलती · नीला = करेंट अफ़ेयर्स · इकाई रंग = PYQ दृष्टिकोण।</span></li>
  </ul>
  <h3 class="t"><span class="code">★</span>What the previous paper asked <span class="hi">· पिछले प्रश्नपत्र में क्या पूछा गया</span></h3>
  <table><tr><th style="width:26%">Syllabus point</th><th>Questions <span class="hi">· प्रश्न</span></th><th style="width:8%">No.</th></tr>{pyq_rows}</table>
  <div class="box tip"><span class="lbl">Strategy <span class="hi">· रणनीति</span></span>
    <p class="en">Point iii gave more than half the questions, at a B.Sc./intro-engineering level. Questions ask <b>why</b> something works or <b>which concept</b> fits a situation, so the Level 2 and 3 "how it works" parts matter more than lists of facts.</p>
    <p class="hi">बिंदु iii से आधे से अधिक प्रश्न आए, स्तर B.Sc./इंजीनियरिंग-परिचय जैसा। प्रश्न पूछते हैं कि कोई चीज़ <b>क्यों</b> काम करती है या कौन-सी <b>अवधारणा</b> लागू होती है, इसलिए स्तर 2 व 3 के "कैसे काम करता है" भाग तथ्यों की सूची से अधिक महत्वपूर्ण हैं।</p></div>
  <h3 class="t"><span class="code">≡</span>Contents <span class="hi">· विषय-सूची</span></h3>
  <div class="toc">{unit_rows}
    <div class="row"><span class="pill" style="background:#334155">★</span><div><a href="#pyqs"><b>All PYQs solved</b></a> · <a href="#glossary"><b>Glossary</b></a> · <a href="#oneliners"><b>One-liners</b></a><br><span class="hi">सभी PYQ हल · शब्दावली · वन-लाइनर</span></div></div>
  </div>
</section>
"""


# ------------------------------------------------------------------ back matter
def pyq_section():
    out = ['<section class="page-break u0" id="pyqs"><div class="unit" style="background:linear-gradient(120deg,#1e1b4b,#334155)">'
           '<div class="no">PREVIOUS YEAR PAPER · <span class="hi" style="display:inline;font-size:10pt">पिछले वर्ष का प्रश्नपत्र</span></div>'
           '<h2>All PYQs: solved, explained, linked</h2><span class="hi">सभी प्रश्न: हल, व्याख्या और टॉपिक-लिंक सहित</span>'
           '<div class="syl">Same order as the scanned PDF. "Read" chips open the section that teaches the concept.'
           ' <span class="hi">· स्कैन PDF के क्रम में। "पढ़ें" पर क्लिक कर संबंधित टॉपिक खोलें।</span></div></div>']
    for q in PYQS:
        CTX["anchor"], CTX["label"] = f"pyq-{q['n']}", f"PYQ {q['n']}"
        out.append(qcard(q, q["n"], f"pyq-{q['n']}"))
    out.append("</section>")
    return "\n".join(out)


def glossary_section(doc="p2", sid="glossary"):
    terms = {k: g for k, g in GL.items() if g["doc"] == doc}
    out = [f'<section class="page-break u0" id="{sid}"><div class="unit" style="background:linear-gradient(120deg,#334155,#4338ca)">'
           '<div class="no">TERMINOLOGY · <span class="hi" style="display:inline;font-size:10pt">शब्दावली</span></div>'
           f'<h2>Glossary: {len(terms)} terms</h2><span class="hi">पारिभाषिक शब्द: सरल व्याख्या सहित</span>'
           '<div class="syl">§ chips under each term link back to every place it is used. <span class="hi">· हर शब्द के नीचे § चिह्न उन सभी स्थानों से जोड़ते हैं जहाँ वह आया है।</span></div></div><div class="gl">']
    letter = None
    for key, g in sorted(terms.items(), key=lambda kv: kv[1]["term"].lower()):
        L = g["term"][0].upper()
        if not L.isalpha():
            L = "#"
        if L != letter:
            letter = L
            out.append(f'<h4 class="letter">{L}</h4>')
        CTX["anchor"] = None
        aka = f' <span class="small">({", ".join(g["aliases"])})</span>' if g["aliases"] else ""
        uses = "".join(f'<a href="#{a}">§ {lab}</a>' for a, lab in g["refs"])
        utag = (f'<span class="tagk u">{g["unit"]}</span>' if doc == "p1"
                else f'<span class="tagu t{UNITS.get(g["unit"], "u3")[1:]} u">{g["unit"]}</span>')
        out.append(f'<div class="ge" id="{key}"><span class="t">{g["term"]}</span>{aka} <span class="hi">· <span class="th">{g["hi"]}</span></span> '
                   f'{utag}'
                   f'<div class="d">{inline(g["en"], record=False)}</div><div class="dh hi">{inline(g["hd"], record=False)}</div>'
                   + (f'<div class="uses">Used in: {uses}</div>' if uses else "") + "</div>")
    out.append("</div></section>")
    return "\n".join(out)


def oneliner_section():
    CTX["anchor"], CTX["label"] = "oneliners", "One-liners"
    items = "".join(f"<li>{bi(x)}</li>" for x in ONELINERS)
    return ('<section class="page-break u0" id="oneliners"><div class="unit" style="background:linear-gradient(120deg,#0f766e,#4338ca)">'
            '<div class="no">LAST-DAY REVISION · <span class="hi" style="display:inline;font-size:10pt">अंतिम दिन का रिवीज़न</span></div>'
            f'<h2>{len(ONELINERS)} one-liners</h2><span class="hi">याद रखने योग्य वन-लाइनर</span></div>'
            f'<ol class="oneliners">{items}</ol>'
            '<div class="box tip"><span class="lbl">All the best <span class="hi">· शुभकामनाएँ</span></span><p class="en">Read the "why" behind every answer. This paper rewards understanding over rote facts.</p>'
            '<p class="hi">हर उत्तर के पीछे का "क्यों" समझें। यह प्रश्नपत्र रटने से अधिक समझ को पुरस्कृत करता है।</p></div></section>')



# ------------------------------------------------------------------ question bank PDF
KIND = {"stmt": ("Statements", "कथन"), "ar": ("Assertion–Reason", "अभिकथन–कारण")}


def _optlen(o):
    return len(re.sub(r"<[^>]+>", "", o.split(" · ")[0]))


HOWTO_KEY = """    <li><span class="en">Each unit has <b>100 questions sorted Level 1 → Level 3</b>, followed by an <b>answer key</b> and <b>explanations</b>. Attempt a block without looking, then check.</span>
        <span class="hi">हर इकाई में <b>स्तर 1 → स्तर 3 क्रम में 100 प्रश्न</b>, फिर <b>उत्तर कुंजी</b> और <b>व्याख्या</b>। पहले बिना देखे हल करें, फिर जाँचें।</span></li>
    <li><span class="en">Click a <b>question number</b> to jump to its explanation, and the number in the explanation to jump back.</span>
        <span class="hi">प्रश्न संख्या पर क्लिक कर उसकी व्याख्या पर जाएँ; व्याख्या की संख्या से वापस आएँ।</span></li>
"""
HOWTO_ANS = """    <li><span class="en">Each unit has <b>100 questions sorted Level 1 → Level 3</b>. The <b>green line under every question</b> gives its answer and explanation. Cover it with a strip of paper while you solve, then slide it down to check.</span>
        <span class="hi">हर इकाई में <b>स्तर 1 → स्तर 3 क्रम में 100 प्रश्न</b>। <b>हर प्रश्न के नीचे हरी पंक्ति</b> में उत्तर और व्याख्या है। हल करते समय उसे कागज़ की पट्टी से ढकें, फिर खिसकाकर जाँचें।</span></li>
"""


def bank_doc(with_ans=False):
    """with_ans=True puts the answer and explanation right under each question (no key or explanation block)."""
    LINKS["on"] = False
    CTX["anchor"] = None
    units = P2U
    out = []
    rows = ""
    for u in units:
        lv = Counter(q["level"] for q in BANK[u])
        kd = Counter(q["kind"] for q in BANK[u])
        ab = Counter("ABCD"[q["ci"]] for q in BANK[u])
        rows += (f'<tr><td><a href="#bank-{u}"><b>{u}</b> {UNIT_META[u]["en"]}</a></td><td>{len(BANK[u])}</td>'
                 f'<td>{lv[1]} / {lv[2]} / {lv[3]}</td><td>{kd["stmt"] + kd["ar"]}</td>'
                 f'<td>{ab["A"]} / {ab["B"]} / {ab["C"]} / {ab["D"]}</td></tr>')
    chips = "".join(f'<div class="chip"><b>Unit {u}</b>{UNIT_META[u]["en"]}<br><span class="hi">{UNIT_META[u]["hi"]}</span></div>' for u in units)
    total = sum(len(BANK[u]) for u in units)
    out.append(f"""
<section class="cover">
  <div><span class="tag">GENERAL STUDIES · PAPER II · PART "A" &nbsp;|&nbsp; <span class="hi">सामान्य अध्ययन · प्रश्नपत्र II · भाग "क"</span></span></div>
  <h1>Question Bank <span class="hi">प्रश्न बैंक</span></h1>
  <div class="sub">{total} MCQs: 100 for each of points ii, iii, iv, vi &amp; vii. Beginner → Advanced, in the style of the previous-year paper, {"with the answer and explanation under every question" if with_ans else "with answer keys and explanations"}.<br>
    <span class="hi">{total} बहुविकल्पीय प्रश्न: बिंदु ii, iii, iv, vi व vii में से प्रत्येक के 100। प्रारंभिक → उन्नत, पिछले प्रश्नपत्र की शैली में, {"हर प्रश्न के नीचे उत्तर व व्याख्या सहित" if with_ans else "उत्तर कुंजी व व्याख्या सहित"}।</span></div>
  <div class="levels-strip"><div style="background:var(--l1)">L1 · Beginner <span class="hi">प्रारंभिक</span></div><div style="background:var(--l2)">L2 · Intermediate <span class="hi">मध्यम</span></div><div style="background:var(--l3)">L3 · Advanced <span class="hi">उन्नत</span></div></div>
  <div class="chips">{chips}</div>
  <div class="foot"><span>Companion to the GS Paper II Notes · <span class="hi">नोट्स का साथी</span></span><span>Updated: Nov 2026</span></div>
</section>
<section class="page-break u0">
  <div class="unit" style="background:#334155"><div class="no">START HERE · <span class="hi" style="display:inline;font-size:10pt">शुरुआत यहाँ से</span></div><h2>How to use this question bank</h2><span class="hi">इस प्रश्न बैंक का उपयोग कैसे करें</span></div>
  <ul class="bl">
{HOWTO_ANS if with_ans else HOWTO_KEY}    <li><span class="en">Each explanation ends with a <b>§ chip</b> (e.g., § iii-F). It names the section of the <b>Notes PDF</b> to revise if you got it wrong.</span>
        <span class="hi">हर व्याख्या के अंत में <b>§ चिह्न</b> (जैसे § iii-F) बताता है कि गलत होने पर <b>नोट्स PDF</b> का कौन-सा खंड दोहराना है।</span></li>
    <li><span class="en">Question types match the real paper: direct, "which is NOT", <b>statement-based</b> ("which is/are correct") and <b>assertion–reason</b>.</span>
        <span class="hi">प्रश्नों के प्रकार वास्तविक प्रश्नपत्र जैसे: सीधे, "कौन-सा नहीं", <b>कथन-आधारित</b> और <b>अभिकथन–कारण</b>।</span></li>
  </ul>
  <h3 class="t"><span class="code">≡</span>Units <span class="hi">· इकाइयाँ</span></h3>
  <table><tr><th>Unit</th><th>Questions</th><th>L1 / L2 / L3</th><th>Statement &amp; A–R</th><th>Answers A / B / C / D</th></tr>{rows}</table>
  <div class="box tip"><span class="lbl">Target <span class="hi">· लक्ष्य</span></span>
    <p class="en">Aim for 90%+ on Level 1, 75%+ on Level 2 and 60%+ on Level 3 before the exam. Re-read the § section for every wrong answer.</p>
    <p class="hi">परीक्षा से पहले स्तर 1 में 90%+, स्तर 2 में 75%+, स्तर 3 में 60%+ का लक्ष्य रखें। हर गलत उत्तर पर § खंड दोबारा पढ़ें।</p></div>
</section>""")
    for u in units:
        m = UNIT_META[u]
        qs = BANK[u]
        lv = Counter(q["level"] for q in qs)
        out.append(f'<section class="page-break {m["cls"]}" id="bank-{u}"><div class="unit"><div class="no">UNIT {u} · 100 QUESTIONS '
                   f'<span class="hi" style="display:inline;font-size:inherit">· इकाई {u} · 100 प्रश्न</span></div><h2>{m["en"]}</h2><span class="hi">{m["hi"]}</span>'
                   f'<div class="syl">Level 1: {lv[1]} · Level 2: {lv[2]} · Level 3: {lv[3]}' + ("" if with_ans else f' · <a href="#key-{u}" style="text-decoration:underline">Answer key →</a>') + '</div></div>')
        cur = None
        for n, q in enumerate(qs, 1):
            if q["level"] != cur:
                cur = q["level"]
                en, hi = LEVEL[cur]
                out.append(f'<div class="lvl l{cur}"><span class="pill">{en}</span><span class="hi">{hi}</span><span class="bar"></span></div>')
            kind = KIND.get(q["kind"])
            ktag = f'<span class="tagk">{kind[0]} <span class="hi">· {kind[1]}</span></span>' if kind else ""
            one = q["kind"] in ("stmt", "ar") or max(_optlen(o) for o in q["opts"]) > 38
            opts = "".join(f"<div>({'ABCD'[k]}) {inline(o)}</div>" for k, o in enumerate(q["opts"]))
            if with_ans:
                ans = re.sub(r" · [^·]*$", "", q["opts"][q["ci"]]) if q["kind"] in ("stmt", "ar") else q["opts"][q["ci"]]
                out.append(f'<div class="bq" id="q-{u}-{n}"><div class="meta"><span class="num">{n}</span>{level_pill(q["level"])}{ktag}</div>'
                           f'<div class="qe">{inline(q["qe"])}</div><div class="qh hi">{inline(q["qh"])}</div>'
                           f'<div class="opts2{" one" if one else ""}">{opts}</div>'
                           f'<div class="bqa"><b class="k">✔ ({"ABCD"[q["ci"]]}) {inline(ans)}</b> — {inline(q["we"])}'
                           + (f' <span class="hi">{inline(q["wh"])}</span>' if q.get("wh") else "") + f' {seclink(q["sec"], True)}</div></div>')
                continue
            out.append(f'<div class="bq" id="q-{u}-{n}"><div class="meta"><a class="num" href="#a-{u}-{n}">{n}</a>{level_pill(q["level"])}{ktag}</div>'
                       f'<div class="qe">{inline(q["qe"])}</div><div class="qh hi">{inline(q["qh"])}</div>'
                       f'<div class="opts2{" one" if one else ""}">{opts}</div></div>')
        if with_ans:
            out.append("</section>")
            continue
        # answer key grid
        cells = "".join(
            ("<tr>" if i % 10 == 0 else "") + f'<td><a href="#a-{u}-{i + 1}">{i + 1}<b>{"ABCD"[q["ci"]]}</b></a></td>' + ("</tr>" if i % 10 == 9 else "")
            for i, q in enumerate(qs))
        out.append(f'<div class="page-break" id="key-{u}"></div><h3 class="t"><span class="code">✔</span>Answer key: unit {u} <span class="hi">· उत्तर कुंजी</span></h3>'
                   f'<table class="key">{cells}</table>'
                   f'<div class="score">Score <span class="hi">· अंक</span>: &nbsp; L1 ____ / {lv[1]} &nbsp;·&nbsp; L2 ____ / {lv[2]} &nbsp;·&nbsp; L3 ____ / {lv[3]} &nbsp;·&nbsp; <b>Total ____ / {len(qs)}</b></div>'
                   f'<h3 class="t"><span class="code">?</span>Explanations <span class="hi">· व्याख्या</span></h3><div class="exl">')
        for n, q in enumerate(qs, 1):
            ans = re.sub(r" · [^·]*$", "", q["opts"][q["ci"]]) if q["kind"] in ("stmt", "ar") else q["opts"][q["ci"]]
            out.append(f'<div class="ex" id="a-{u}-{n}"><a class="num" href="#q-{u}-{n}">{n}</a> '
                       f'<b class="k">({"ABCD"[q["ci"]]}) {inline(ans)}</b> — {inline(q["we"])}'
                       + (f' <span class="hi">{inline(q["wh"])}</span>' if q.get("wh") else "")
                       + f' {seclink(q["sec"], True)}</div>')
        out.append("</div></section>")
    LINKS["on"] = True
    return "\n".join(out)


# ------------------------------------------------------------------ current affairs PDF
HOT = re.compile(r"(Aug|Sep|Oct|Nov|Dec)\w*[^0-9]*2026|Jul–Aug 2026")


def _opts_html(opts):
    one = max(_optlen(o) for o in opts) > 38
    return f'<div class="opts2{" one" if one else ""}">' + "".join(f"<div>({'ABCD'[k]}) {inline(o)}</div>" for k, o in enumerate(opts)) + "</div>"


def ca_doc():
    LINKS["on"] = False
    CTX["anchor"] = None
    total = sum(len(v) for v in CA.values())
    lv_all = Counter(q["level"] for v in CA.values() for q in v)
    out = []
    chips = "".join(f'<div class="chip"><b>{code} · {en}</b>{len(CA[code])} questions <span class="hi">· {hi}</span></div>'
                    for code, _f, en, hi, *_c in CA_SECS)
    out.append(f"""
<section class="cover ca">
  <div><span class="tag">MP SI · GS PAPER II · POINT (i) &amp; ITS LINKS &nbsp;|&nbsp; <span class="hi">करेंट अफ़ेयर्स</span></span></div>
  <h1>Current Affairs 2025–26 <span class="hi">करेंट अफ़ेयर्स 2025–26</span></h1>
  <div class="sub">{total} MCQs on events from January 2025 to November 2026, in 10 areas. Built from the current-affairs questions of the 2026 paper, with answer keys, explanations and bonus facts.<br>
    <span class="hi">जनवरी 2025 से नवंबर 2026 तक की घटनाओं पर {total} प्रश्न, 10 क्षेत्रों में; 2026 के पेपर के करेंट अफ़ेयर्स प्रश्नों के पैटर्न पर, उत्तर-कुंजी व व्याख्या सहित।</span></div>
  <div class="levels-strip"><div style="background:var(--l1)">L1 · Headline <span class="hi">मुख्य</span> ({lv_all[1]})</div><div style="background:var(--l2)">L2 · Details <span class="hi">विवरण</span> ({lv_all[2]})</div><div style="background:var(--l3)">L3 · Fine print <span class="hi">बारीकी</span> ({lv_all[3]})</div></div>
  <div class="chips">{chips}</div>
  <div class="foot"><span>Companion to the GS Paper II Notes &amp; Question Bank</span><span>Facts checked up to 29 Nov 2026</span></div>
</section>""")
    # ---- PYQ analysis
    rows = ""
    for p in CA_PYQS:
        ans = p.get("ansx") or p["opts"][p["ans"]]
        kind = ('<span class="kind-recent">Recent</span> <span class="hi">· ताज़ा</span>' if p["kind"] == "recent"
                else '<span class="kind-static">Static</span> <span class="hi">· स्थिर</span>')
        rows += f'<tr><td><a href="#cap-{p["n"]}"><b>Q{p["n"]}</b></a></td><td>{inline(p["qe"])}</td><td><b>{inline(ans)}</b></td><td>{p["when"]}</td><td>{kind}</td></tr>'
    out.append(f"""
<section class="page-break u0">
  <div class="unit" style="background:#7c2d12"><div class="no">PYQ ANALYSIS · <span class="hi" style="display:inline;font-size:10pt">पिछले वर्ष के प्रश्नों का विश्लेषण</span></div><h2>What the 2026 paper asked</h2><span class="hi">2026 के पेपर में करेंट अफ़ेयर्स से क्या पूछा गया</span></div>
  <table class="pyqt"><tr><th>Q</th><th>Question</th><th>Answer</th><th>Event date</th><th>Type</th></tr>{rows}</table>
  <h3 class="t"><span class="code">!</span>Five lessons <span class="hi">· पाँच सबक़</span></h3>
  <ul class="bl">
    <li><span class="en"><b>Very recent events are asked.</b> The paper (MP SI phase II, April 2026) asked about events only <b>5–10 weeks</b> old: Kalari Leap (Feb 2026) and the India–Italy talks (20 Mar 2026). For a January 2027 paper, <b>Sept–Dec 2026 is the hottest window</b>. See the 'Last four months' page at the end.</span>
        <span class="hi">बहुत ताज़ा घटनाएँ पूछी गईं (5–10 सप्ताह पुरानी)। जनवरी 2027 के पेपर हेतु <b>सितंबर–दिसंबर 2026 सबसे अहम</b>।</span></li>
    <li><span class="en"><b>Five of eight were 'static' facts in a current-affairs label</b>: Hubble (1998), NavIC, COP28 (2023), NBA (2003), BSL-3 lab (2022). The Notes PDF covers these, and this bank adds the latest news around them.</span>
        <span class="hi">आठ में से पाँच 'स्थिर' तथ्य थे (हबल, NavIC, COP28, NBA, BSL-3)।</span></li>
    <li><span class="en"><b>Two questions on one event</b> (Kalari Leap: where + which command). Learn every exercise as <b>name → partner → venue → edition → who led it</b>.</span>
        <span class="hi">एक ही घटना पर दो प्रश्न: हर अभ्यास का नाम, साझेदार, स्थान, संस्करण, नेतृत्व याद करें।</span></li>
    <li><span class="en"><b>Designations matter.</b> 'Foreign Office Consultations' are official-level talks, so the answer was a Secretary, not the PM. Know who holds which post (chiefs, CJI, RBI, ISRO...).</span>
        <span class="hi">पद महत्त्वपूर्ण: FOC अधिकारी-स्तरीय वार्ता है, अतः उत्तर सचिव था, प्रधानमंत्री नहीं।</span></li>
    <li><span class="en"><b>This answer sheet lost 3 of the 6 current-affairs questions whose answers are visible</b>: Q8 and Q31 were wrong, and Q47 was skipped. That is the gap this bank is built to close.</span>
        <span class="hi">इस उत्तर-पत्रक में दिखने वाले 6 में से 3 प्रश्न गए (Q8, Q31 गलत; Q47 छोड़ा)। यही कमी यह बैंक दूर करता है।</span></li>
  </ul>
</section>""")
    out.append('<section class="page-break u0"><div class="unit" style="background:#7c2d12"><div class="no">SOLVED · <span class="hi" style="display:inline;font-size:10pt">हल सहित</span></div>'
               '<h2>The current-affairs PYQs, solved</h2><span class="hi">करेंट अफ़ेयर्स PYQ, व्याख्या सहित</span></div>')
    out.append('''  <div class="box tip"><span class="lbl">How to use <span class="hi">· उपयोग कैसे करें</span></span>
    <p class="en">Do one section (≈30 questions) in one sitting without looking, then check the key and read <b>every</b> explanation. Explanations carry extra facts that are not asked in the question itself. Each question shows its <b>event date</b>. Re-attempt your wrong ones after 3 days. In the last week, revise the 'Last four months' page and check the 'Watch list'.</p>
    <p class="hi">एक बैठक में एक खंड (≈30 प्रश्न) बिना देखे हल करें, फिर कुंजी जाँचें और <b>हर</b> व्याख्या पढ़ें (उनमें अतिरिक्त तथ्य हैं)। हर प्रश्न पर घटना-तिथि दी है। गलत प्रश्न 3 दिन बाद दोबारा करें। अंतिम सप्ताह में 'अंतिम चार माह' पृष्ठ व 'वॉच लिस्ट' देखें।</p></div>''')
    for p in CA_PYQS:
        ans = p.get("ansx") or f'({"ABCD"[p["ans"]]}) {p["opts"][p["ans"]]}'
        kind = "Recent event" if p["kind"] == "recent" else "Static fact"
        out.append(f'<div class="bq" id="cap-{p["n"]}" style="--acc:#7c2d12;--accs:#fff0e6"><div class="meta"><span class="num">Q{p["n"]}</span>'
                   f'<span class="tagk">{kind}</span><span class="when">{p["when"]}</span><span class="cand">Sheet: {p["cand"]}</span></div>'
                   f'<div class="qe">{inline(p["qe"])}</div><div class="qh hi">{inline(p["qh"])}</div>{_opts_html(p["opts"])}'
                   f'<div class="ex" style="border:0"><b class="k">Answer: {inline(ans)}</b> — {inline(p["we"])} <span class="hi">{inline(p["wh"])}</span></div></div>')
    out.append("</section>")
    # ---- sections
    for code, _f, en, hi, acc, soft in CA_SECS:
        qs = CA[code]
        lv = Counter(q["level"] for q in qs)
        st = f'style="--acc:{acc};--accs:{soft}"'
        out.append(f'<section class="page-break" {st} id="ca-{code}"><div class="unit"><div class="no">SECTION {code} · {len(qs)} QUESTIONS '
                   f'<span class="hi" style="display:inline;font-size:inherit">· खंड {code} · {len(qs)} प्रश्न</span></div><h2>{en}</h2><span class="hi">{hi}</span>'
                   f'<div class="syl">Level 1: {lv[1]} · Level 2: {lv[2]} · Level 3: {lv[3]} · <a href="#cakey-{code}" style="text-decoration:underline">Answer key →</a></div></div>')
        cur = None
        for n, q in enumerate(qs, 1):
            if q["level"] != cur:
                cur = q["level"]
                le, lh = {1: ("LEVEL 1 · HEADLINE EVENTS", "स्तर 1 · मुख्य घटनाएँ"), 2: ("LEVEL 2 · DETAILS", "स्तर 2 · विवरण"),
                          3: ("LEVEL 3 · FINE PRINT", "स्तर 3 · बारीकियाँ")}[cur]
                out.append(f'<div class="lvl l{cur}"><span class="pill">{le}</span><span class="hi">{lh}</span><span class="bar"></span></div>')
            kind = KIND.get(q["kind"])
            ktag = f'<span class="tagk">{kind[0]} <span class="hi">· {kind[1]}</span></span>' if kind else ""
            opts = _opts_html(q["opts"]) if q["kind"] == "mcq" else ('<div class="opts2 one">' + "".join(f"<div>({'ABCD'[k]}) {inline(o)}</div>" for k, o in enumerate(q["opts"])) + "</div>")
            out.append(f'<div class="bq" id="caq-{code}-{n}"><div class="meta"><a class="num" href="#caa-{code}-{n}">{code}{n}</a>{level_pill(q["level"])}'
                       f'<span class="when">{q["when"]}</span>{ktag}</div>'
                       f'<div class="qe">{inline(q["qe"])}</div><div class="qh hi">{inline(q["qh"])}</div>{opts}</div>')
        cells = "".join(
            ("<tr>" if i % 10 == 0 else "") + f'<td><a href="#caa-{code}-{i + 1}">{i + 1}<b>{"ABCD"[q["ci"]]}</b></a></td>' + ("</tr>" if i % 10 == 9 else "")
            for i, q in enumerate(qs))
        if len(qs) % 10:
            cells += "</tr>"
        out.append(f'<div class="page-break" id="cakey-{code}"></div><h3 class="t"><span class="code">✔</span>Answer key: section {code} <span class="hi">· उत्तर कुंजी</span></h3>'
                   f'<table class="key">{cells}</table>'
                   f'<div class="score">Score <span class="hi">· अंक</span>: &nbsp; L1 ____ / {lv[1]} &nbsp;·&nbsp; L2 ____ / {lv[2]} &nbsp;·&nbsp; L3 ____ / {lv[3]} &nbsp;·&nbsp; <b>Total ____ / {len(qs)}</b></div>'
                   f'<h3 class="t"><span class="code">?</span>Explanations <span class="hi">· व्याख्या</span></h3><div class="exl">')
        for n, q in enumerate(qs, 1):
            ans = re.sub(r" · [^·]*$", "", q["opts"][q["ci"]]) if q["kind"] in ("stmt", "ar") else q["opts"][q["ci"]]
            out.append(f'<div class="ex" id="caa-{code}-{n}"><a class="num" href="#caq-{code}-{n}">{code}{n}</a> '
                       f'<b class="k">({"ABCD"[q["ci"]]}) {inline(ans)}</b> — {inline(q["we"])}'
                       + (f' <span class="hi">{inline(q["wh"])}</span>' if q.get("wh") else "") + "</div>")
        out.append("</div></section>")
    # ---- last four months + watch list
    hot = [(code, n, q) for code, *_x in CA_SECS for n, q in enumerate(CA[code], 1) if HOT.search(q["when"])]
    rows = "".join(f'<tr><td><a href="#caq-{c}-{n}"><b>{c}{n}</b></a></td><td>{q["when"]}</td><td>{inline(q["qe"])}</td><td><b>{inline(q["opts"][q["ci"]])}</b></td></tr>'
                   for c, n, q in hot if q["kind"] == "mcq")
    wrows = "".join(f"<tr><td><b>{a}</b></td><td>{b}</td><td>{c} <span class=\"hi\">· {d}</span></td></tr>" for a, b, c, d in CA_WATCH)
    out.append(f"""
<section class="page-break u0" id="ca-hot">
  <div class="unit" style="background:#7c2d12"><div class="no">LAST-WEEK REVISION · <span class="hi" style="display:inline;font-size:10pt">अंतिम सप्ताह की दोहराई</span></div><h2>The last four months (Aug–Nov 2026)</h2><span class="hi">अंतिम चार माह: सबसे अधिक संभावित</span>
  <div class="syl">Question → answer, for every question in this bank about Aug–Nov 2026. The 2026 paper asked events this recent. <span class="hi">· सबसे ताज़ी घटनाएँ एक नज़र में।</span></div></div>
  <table class="hot"><tr><th>#</th><th>When</th><th>Question</th><th>Answer</th></tr>{rows}</table>
  <h3 class="t"><span class="code">⌚</span>Watch list: check these before the exam <span class="hi">· परीक्षा से पहले ज़रूर देखें</span></h3>
  <p class="en" style="font-size:9.8pt">These were scheduled after this edition was finalised (29 Nov 2026), so their outcomes are not in the bank. Look them up in the last two weeks before the paper.</p>
  <p class="hi" style="font-size:9.6pt">ये घटनाएँ इस संस्करण (29 नवंबर 2026) के बाद होनी थीं; परीक्षा से दो सप्ताह पहले इनके परिणाम अवश्य देखें।</p>
  <table><tr><th>Event</th><th>When</th><th>What to note</th></tr>{wrows}</table>
</section>""")
    LINKS["on"] = True
    return "\n".join(out)


# ------------------------------------------------------------------ Paper I: travellers' accounts & books PDF
def unit_top_p1(uid, doc="p1"):
    """One line under a chapter's mini-contents: the PYQs it answers and its practice questions."""
    pq = [p for p in TQ if any(s.split("-")[0] == uid for s in p["read"])] if doc == "p1" else []
    nums = [i for i, q in enumerate(DOC_Q[doc], 1) if q["sec"].split("-")[0] == uid]
    chips = "".join(f'<a class="pyqref" href="#tq-{p["n"]}">PYQ {p["n"]} · {p["topic"]}</a>' for p in pq)
    if nums:
        chips += (f'<a class="pyqref" href="#tp-{nums[0]}" style="background:#fffbea;color:#92400e">Practice Q{nums[0]}–{nums[-1]} '
                  f'<span class="hi">· अभ्यास</span></a>')
    lab = '<span class="lab">PYQs &amp; PRACTICE <span class="hi">· प्रश्न व अभ्यास</span></span>' if pq else '<span class="lab">PRACTICE <span class="hi">· अभ्यास</span></span>'
    return f'<div class="asked">{lab}{chips}</div>' if chips else ""


def unit_end_p1(uid):
    return ""


def tq_card(p):
    CTX["anchor"], CTX["label"] = f"tq-{p['n']}", f"PYQ {p['n']}"
    opts = (_opts_html(p["opts"]) if p.get("opts") else
            '<div class="small">Options are not visible in the photo. <span class="hi">· विकल्प फ़ोटो में नहीं दिखे।</span></div>')
    ans = p.get("ansx") or f'({"ABCD"[p["ans"]]}) {p["opts"][p["ans"]]}'
    read = "".join(seclink(s, True) for s in p["read"])
    return (f'<div class="q" id="tq-{p["n"]}"><div class="meta"><span class="num">PYQ {p["n"]}</span><span class="qid">Q-ID {p["qid"]}</span>'
            f'<span class="tagk">{inline(p["format"])}</span><span class="when">{p["era"]}</span><span class="cand">Sheet: {inline(p["cand"])}</span></div>'
            f'<div class="qe">{inline(p["qe"])}</div><div class="qh hi">{inline(p["qh"])}</div>{opts}'
            f'<div class="ans">✔ <b class="k">{inline(ans)}</b></div>'
            f'<div class="why">{inline(p["we"])}<span class="hi">{inline(p["wh"])}</span></div>'
            f'<div class="read"><span class="small">Read <span class="hi">· पढ़ें</span>:</span>{read}</div></div>\n')


def p1_doc():
    CTX["doc"] = "p1"
    chapters = render_units(P1_FILES, "p1")      # first, so glossary back-links are collected
    lv = Counter(q["level"] for q in P1Q)
    n_terms = sum(1 for g in GL.values() if g["doc"] == "p1")
    chips = "".join(f'<div class="chip"><b>{u[1:]} · {UNIT_META[u]["en"]}</b><span class="hi">{UNIT_META[u]["hi"]}</span></div>' for u in P1U)
    out = [f"""
<section class="cover p1">
  <div><span class="tag">GS PAPER I · PART "A" · POINT (i) · HISTORY &nbsp;|&nbsp; <span class="hi">सामान्य अध्ययन · प्रश्नपत्र I · भाग "क"</span></span></div>
  <h1>Travellers' Accounts &amp; History Books <span class="hi">यात्रियों के विवरण एवं ऐतिहासिक ग्रंथ</span></h1>
  <div class="sub">"Accounts of social life given by travellers who came to the subcontinent in the 11th–14th centuries" in full depth, plus every earlier and later traveller and book the paper asks about. {len(TQ)} PYQs solved · {len(P1Q)} practice MCQs · {n_terms} glossary terms · {len(P1_ONELINERS)} one-liners.<br>
    <span class="hi">"11वीं से 14वीं शताब्दी में उपमहाद्वीप में आए यात्रियों द्वारा दिए गए सामाजिक जीवन के विवरण" पूरी गहराई से, साथ में पहले व बाद के वे सभी यात्री और ग्रंथ जो पेपर में पूछे जाते हैं।</span></div>
  <div class="levels-strip"><div style="background:var(--l1)">L1 · Beginner <span class="hi">प्रारंभिक</span></div><div style="background:var(--l2)">L2 · Intermediate <span class="hi">मध्यम</span></div><div style="background:var(--l3)">L3 · Advanced <span class="hi">उन्नत</span></div></div>
  <div class="chips">{chips}</div>
  <div class="foot"><span>Made for Ashu Bhaiya · <span class="hi">आशु भैया के लिए</span></span><span>Updated: Nov 2026</span></div>
</section>"""]
    rows = "".join(f'<tr><td><a href="#tq-{p["n"]}"><b>{p["n"]}</b></a></td><td>{inline(p["asked"])}</td><td><b>{inline(p["key"])}</b></td>'
                   f'<td>{inline(p["format"])}</td><td>{p["era"]}</td><td>{inline(p["cand"])}</td></tr>' for p in TQ)
    toc = "".join(
        f'<div class="row"><span class="pill {UNIT_META[u]["cls"]}" style="background:var(--acc)">{u[1:]}</span><div>'
        f'<a href="#u-{u}"><b>{UNIT_META[u]["en"]}</b></a><br><span class="hi">{UNIT_META[u]["hi"]}</span>'
        f'<div class="secs">' + "".join(f'<a href="#s-{s}"><b>{SECTIONS[s]["code"]}</b> {SECTIONS[s]["en"]}</a>' for s in UNIT_SECS[u]) + "</div></div></div>"
        for u in P1U)
    out.append(f"""
<section class="page-break u0">
  <div class="unit" style="background:#7c2d12"><div class="no">START HERE · <span class="hi" style="display:inline;font-size:10pt">शुरुआत यहाँ से</span></div><h2>What the paper asked, and how to use these notes</h2><span class="hi">पेपर में क्या पूछा गया, और इन नोट्स का उपयोग कैसे करें</span></div>
  <table class="tqt"><tr><th>PYQ</th><th>Asked <span class="hi">· प्रश्न</span></th><th>Answer <span class="hi">· उत्तर</span></th><th>Format <span class="hi">· प्रकार</span></th><th>Period <span class="hi">· काल</span></th><th>Sheet <span class="hi">· उत्तर-पत्रक</span></th></tr>{rows}</table>
  <h3 class="t"><span class="code">!</span>Five lessons from these questions <span class="hi">· इन प्रश्नों से पाँच सबक़</span></h3>
  <ul class="bl">
    <li><span class="en"><b>The syllabus line is asked literally, and deeply.</b> Four of the eight questions sit inside the 11th–14th century window (Rajatarangini, Tabula Rogeriana, the devadasi account, Mirabilia Descripta), and three of them go beyond the NCERT chapter. Expect Odoric, Montecorvino, Marignolli, Zhao Rugua, Wassaf, al-Umari and the fine detail of Al-Biruni, Marco Polo and Ibn Battuta. <a class="secref" href="#u-T3">Chapters 3–4</a></span>
        <span class="hi"><b>पाठ्यक्रम की पंक्ति शब्दशः और गहराई से पूछी जाती है।</b> आठ में से चार प्रश्न 11वीं–14वीं सदी से थे, और उनमें से तीन NCERT अध्याय से आगे के। ओडोरिक, मॉन्टेकोर्विनो, मारिग्नोली, झाओ रुगुआ, वस्साफ़, अल-उमरी और अल-बिरूनी, मार्को पोलो व इब्न बतूता की बारीकियाँ अपेक्षित।</span></li>
    <li><span class="en"><b>"Work → author" is the main format</b> (6 of 8). Learn every traveller as one card: name + country + book + language + patron. The wrong options always come from the same family: four Aurangzeb historians, four foreign travellers, four traveller–book pairs. <a class="secref" href="#u-T7">Chapter 7</a></span>
        <span class="hi"><b>"कृति → लेखक" मुख्य प्रारूप है</b> (8 में से 6)। हर यात्री को एक कार्ड की तरह याद करें: नाम + देश + ग्रंथ + भाषा + संरक्षक। ग़लत विकल्प हमेशा उसी परिवार से आते हैं।</span></li>
    <li><span class="en"><b>"Whom did he serve?"</b> Bernier → Prince Dara Shikoh; Buchanan → Governor-General Wellesley. Know the patron or employer of every traveller: Seleucus, Mahmud of Ghazni, Roger II, Muhammad bin Tughlaq, Shah Rukh, James I, Dara Shikoh, Wellesley.</span>
        <span class="hi"><b>"वह किसकी सेवा में था?"</b> बर्नियर → दारा शिकोह; बुकानन → वेलेज़्ली। हर यात्री का संरक्षक/नियोक्ता याद रखें।</span></li>
    <li><span class="en"><b>One question was interpretive:</b> an observation → what it demonstrates. Answer with the big social theme (caste-based segregation), not a fancy modern term (Sanskritisation). <a class="secref" href="#u-T8">Chapter 8</a> arranges every traveller's observations by theme.</span>
        <span class="hi"><b>एक प्रश्न व्याख्यात्मक था:</b> अवलोकन → यह क्या दर्शाता है। बड़े सामाजिक विषय (जातिगत पृथक्करण) से उत्तर दें, आधुनिक शब्द (संस्कृतीकरण) से नहीं। अध्याय 8 में विषयवार अवलोकन।</span></li>
    <li><span class="en"><b>The answer sheet:</b> of the five questions whose answers are visible, three were right (Rajatarangini, Maasir-i-Alamgiri, Mirabilia), one wrong (Xuanzang) and one skipped (Buchanan). Both lost questions were <b>outside</b> the 11th–14th century, so learn the full timeline (<a class="secref" href="#s-T1-B">T1-B</a>) too. Question IDs 122695–122699 run in a block: the setter writes several traveller questions together.</span>
        <span class="hi"><b>उत्तर-पत्रक:</b> जिन पाँच प्रश्नों के उत्तर दिखते हैं, उनमें तीन सही, एक ग़लत (ह्वेनसांग), एक छोड़ा (बुकानन)। दोनों गँवाए प्रश्न 11वीं–14वीं सदी के <b>बाहर</b> थे, अतः पूरी समयरेखा भी याद करें। प्रश्न-ID 122695–122699 एक साथ हैं: पेपर-सेटर कई यात्री-प्रश्न एक साथ बनाता है।</span></li>
  </ul>
  <div class="box tip"><span class="lbl">How to use <span class="hi">· उपयोग कैसे करें</span></span>
    <p class="en">Pass 1: Chapter 1 (big picture + master timeline) and the green Level 1 blocks of every chapter. Pass 2: amber Level 2. Pass 3: red Level 3, the solved PYQs and Chapter 8. Then do the practice questions chapter by chapter. Underlined words open the glossary; § chips link to the one place a fact is explained. Boxes: yellow = tip, purple = memory trick, red = common trap, blue = Madhya Pradesh link, chapter colour = PYQ angle.</p>
    <p class="hi">पहला चरण: अध्याय 1 (समग्र दृष्टि + मुख्य समयरेखा) और हर अध्याय के हरे स्तर 1 भाग। दूसरा: पीले स्तर 2। तीसरा: लाल स्तर 3, हल PYQ और अध्याय 8। फिर अध्यायवार अभ्यास प्रश्न। रेखांकित शब्द शब्दावली खोलते हैं; § चिह्न उस एक स्थान से जोड़ते हैं जहाँ तथ्य समझाया गया है। बॉक्स: पीला = टिप, बैंगनी = ट्रिक, लाल = आम गलती, नीला = मध्य प्रदेश संबंध, अध्याय रंग = PYQ दृष्टिकोण।</p></div>
  <h3 class="t"><span class="code">≡</span>Contents <span class="hi">· विषय-सूची</span></h3>
  <div class="toc">{toc}
    <div class="row"><span class="pill" style="background:#334155">★</span><div><a href="#tpyqs"><b>PYQs solved</b></a> · <a href="#tpractice"><b>Practice MCQs</b></a> · <a href="#toneliners"><b>One-liners</b></a> · <a href="#tglossary"><b>Glossary</b></a><br><span class="hi">हल PYQ · अभ्यास प्रश्न · वन-लाइनर · शब्दावली</span></div></div>
  </div>
</section>""")
    out.append(chapters)
    # ---- solved PYQs
    out.append('<section class="page-break u0" id="tpyqs"><div class="unit" style="background:linear-gradient(120deg,#3b1406,#7c2d12)">'
               '<div class="no">PREVIOUS YEAR PAPER · <span class="hi" style="display:inline;font-size:10pt">पिछले वर्ष का प्रश्नपत्र</span></div>'
               '<h2>The traveller and book PYQs, solved</h2><span class="hi">यात्री व ग्रंथ वाले PYQ: हल, व्याख्या और टॉपिक-लिंक सहित</span>'
               '<div class="syl">In order of period. "Sheet" = the answer marked on the answer sheet in the photos. "Read" chips open the section that teaches it.'
               ' <span class="hi">· काल-क्रम में। "Sheet" = फ़ोटो वाले उत्तर-पत्रक का उत्तर। "पढ़ें" पर क्लिक कर संबंधित टॉपिक खोलें।</span></div></div>')
    out += [tq_card(p) for p in TQ]
    out.append("</section>")
    # ---- practice MCQs, chapter by chapter, then one key and the explanations
    CTX["anchor"] = None
    out.append(f'<section class="page-break u0" id="tpractice"><div class="unit" style="background:linear-gradient(120deg,#7c2d12,#4338ca)">'
               f'<div class="no">PRACTICE · {len(P1Q)} MCQs <span class="hi" style="display:inline;font-size:10pt">· अभ्यास प्रश्न</span></div>'
               f'<h2>Practice questions, chapter by chapter</h2><span class="hi">अध्यायवार अभ्यास प्रश्न</span>'
               f'<div class="syl">Level 1: {lv[1]} · Level 2: {lv[2]} · Level 3: {lv[3]}. In the style of the paper: work → author, traveller → ruler, "what does this show?", statements and assertion–reason. '
               f'<a href="#tkey" style="text-decoration:underline">Answer key →</a></div></div>')
    cur = None
    for n, q in enumerate(P1Q, 1):
        u = q["sec"].split("-")[0]
        if u != cur:
            cur = u
            m = UNIT_META[u]
            out.append(f'<h3 class="t {m["cls"]}"><span class="code">{u[1:]}</span>{m["en"]} <span class="hi">· {m["hi"]}</span></h3>')
        kind = KIND.get(q["kind"])
        ktag = f'<span class="tagk">{kind[0]} <span class="hi">· {kind[1]}</span></span>' if kind else ""
        one = q["kind"] in ("stmt", "ar") or max(_optlen(o) for o in q["opts"]) > 38
        opts = "".join(f"<div>({'ABCD'[k]}) {inline(o)}</div>" for k, o in enumerate(q["opts"]))
        out.append(f'<div class="bq" id="tp-{n}"><div class="meta"><a class="num" href="#ta-{n}">{n}</a>{level_pill(q["level"])}{ktag}</div>'
                   f'<div class="qe">{inline(q["qe"])}</div><div class="qh hi">{inline(q["qh"])}</div>'
                   f'<div class="opts2{" one" if one else ""}">{opts}</div></div>')
    cells = "".join(
        ("<tr>" if i % 10 == 0 else "") + f'<td><a href="#ta-{i + 1}">{i + 1}<b>{"ABCD"[q["ci"]]}</b></a></td>' + ("</tr>" if i % 10 == 9 else "")
        for i, q in enumerate(P1Q))
    if len(P1Q) % 10:
        cells += "</tr>"
    out.append(f'<div class="page-break" id="tkey"></div><h3 class="t"><span class="code">✔</span>Answer key <span class="hi">· उत्तर कुंजी</span></h3>'
               f'<table class="key">{cells}</table>'
               f'<div class="score">Score <span class="hi">· अंक</span>: &nbsp; L1 ____ / {lv[1]} &nbsp;·&nbsp; L2 ____ / {lv[2]} &nbsp;·&nbsp; L3 ____ / {lv[3]} &nbsp;·&nbsp; <b>Total ____ / {len(P1Q)}</b></div>'
               f'<h3 class="t"><span class="code">?</span>Explanations <span class="hi">· व्याख्या</span></h3><div class="exl">')
    for n, q in enumerate(P1Q, 1):
        ans = re.sub(r" · [^·]*$", "", q["opts"][q["ci"]]) if q["kind"] in ("stmt", "ar") else q["opts"][q["ci"]]
        out.append(f'<div class="ex" id="ta-{n}"><a class="num" href="#tp-{n}">{n}</a> '
                   f'<b class="k">({"ABCD"[q["ci"]]}) {inline(ans)}</b> — {inline(q["we"])}'
                   + (f' <span class="hi">{inline(q["wh"])}</span>' if q.get("wh") else "")
                   + f' {seclink(q["sec"], True)}</div>')
    out.append("</div></section>")
    # ---- one-liners + glossary
    CTX["anchor"], CTX["label"] = "toneliners", "One-liners"
    items = "".join(f"<li>{bi(x)}</li>" for x in P1_ONELINERS)
    out.append('<section class="page-break u0" id="toneliners"><div class="unit" style="background:linear-gradient(120deg,#0f766e,#7c2d12)">'
               '<div class="no">LAST-DAY REVISION · <span class="hi" style="display:inline;font-size:10pt">अंतिम दिन का रिवीज़न</span></div>'
               f'<h2>{len(P1_ONELINERS)} one-liners</h2><span class="hi">याद रखने योग्य वन-लाइनर</span></div>'
               f'<ol class="oneliners">{items}</ol></section>')
    out.append(glossary_section("p1", "tglossary"))
    CTX["doc"] = "p2"
    return "\n".join(out)

# ------------------------------------------------------------------ mains strategy + 60-day plan PDF
def plan_doc():
    CTX["doc"] = "p3"
    body = render_units(PLAN_FILES, "p3")
    toc = "".join(
        f'<div class="row"><span class="pill {UNIT_META[u]["cls"]}" style="background:var(--acc)">{u[1:]}</span><div>'
        f'<a href="#u-{u}"><b>{UNIT_META[u]["en"]}</b></a><br><span class="hi">{UNIT_META[u]["hi"]}</span>'
        f'<div class="secs">' + "".join(f'<a href="#s-{s}"><b>{SECTIONS[s]["code"]}</b> {SECTIONS[s]["en"]}</a>' for s in UNIT_SECS[u]) + "</div></div></div>"
        for u in P3U)
    cover = f"""
<section class="cover p1">
  <div><span class="tag">MP SI MAINS · GS PAPER I &amp; II &nbsp;|&nbsp; <span class="hi">मेंस की 2 माह की रणनीति</span></span></div>
  <h1>Mains Strategy &amp; 60-Day Plan <span class="hi">मेंस रणनीति और 60-दिवसीय योजना</span></h1>
  <div class="sub">The advice of the video "MPSI mains 2 month full strategy" (SI Ankit Patel with Manish Patel, All-MP rank 2, 503/600 in mains), unit by unit, checked against the syllabus and matched to the PDFs we have made, with a gap list, corrections and a day-by-day plan.<br>
    <span class="hi">वीडियो "MPSI mains 2 month full strategy" की सलाह इकाईवार, पाठ्यक्रम से जाँची गई और हमारी PDF से मिलाई गई; कमियों की सूची, सुधार और दिन-प्रतिदिन की योजना सहित।</span></div>
  <div class="toc" style="margin-top:10mm;background:#ffffff14;border-color:#ffffff44">{toc}</div>
  <div class="foot"><span>Made for Ashu Bhaiya · <span class="hi">आशु भैया के लिए</span></span><span>Updated: Dec 2026</span></div>
</section>"""
    CTX["doc"] = "p2"
    return cover + body


# ------------------------------------------------------------------ Paper I Part A / Part B notes PDFs
def simple_doc(doc, files, units, qs, ones, pyqs, tag, title_en, title_hi, sub_en, sub_hi):
    CTX["doc"] = doc
    chapters = render_units(files, doc)
    lv = Counter(q["level"] for q in qs)
    chips = "".join(f'<div class="chip"><b>{u[1:]} · {UNIT_META[u]["en"]}</b><span class="hi">{UNIT_META[u]["hi"]}</span></div>' for u in units)
    toc = "".join(
        f'<div class="row"><span class="pill {UNIT_META[u]["cls"]}" style="background:var(--acc)">{u[1:]}</span><div>'
        f'<a href="#u-{u}"><b>{UNIT_META[u]["en"]}</b></a><br><span class="hi">{UNIT_META[u]["hi"]}</span>'
        f'<div class="secs">' + "".join(f'<a href="#s-{s}"><b>{SECTIONS[s]["code"]}</b> {SECTIONS[s]["en"]}</a>' for s in UNIT_SECS[u]) + "</div></div></div>"
        for u in units)
    out = [f"""
<section class="cover p1">
  <div><span class="tag">{tag}</span></div>
  <h1>{title_en} <span class="hi">{title_hi}</span></h1>
  <div class="sub">{sub_en} {len(qs)} practice MCQs · {len(ones)} one-liners.<br><span class="hi">{sub_hi}</span></div>
  <div class="levels-strip"><div style="background:var(--l1)">L1 · Beginner <span class="hi">प्रारंभिक</span></div><div style="background:var(--l2)">L2 · Intermediate <span class="hi">मध्यम</span></div><div style="background:var(--l3)">L3 · Advanced <span class="hi">उन्नत</span></div></div>
  <div class="chips">{chips}</div>
  <div class="foot"><span>Made for Ashu Bhaiya · <span class="hi">आशु भैया के लिए</span></span><span>Updated: Dec 2026</span></div>
</section>
<section class="page-break u0">
  <div class="unit" style="background:#7c2d12"><div class="no">START HERE · <span class="hi" style="display:inline;font-size:10pt">शुरुआत यहाँ से</span></div><h2>How to use these notes</h2><span class="hi">इन नोट्स का उपयोग कैसे करें</span></div>
  <div class="box tip"><span class="lbl">How to use <span class="hi">· उपयोग कैसे करें</span></span>
    <p class="en">Pass 1: the green Level 1 blocks of every chapter. Pass 2: amber Level 2. Pass 3: red Level 3 and the boxes. After each chapter, do its practice questions (the chip under the chapter title shows which). Boxes: yellow = tip, purple = memory trick, red = common trap, blue = Madhya Pradesh, chapter colour = asked in the paper. Sources follow the strategy video: wide, not deep; every syllabus line covered.</p>
    <p class="hi">पहला चरण: हर अध्याय के हरे स्तर 1 भाग। दूसरा: पीले स्तर 2। तीसरा: लाल स्तर 3 और बॉक्स। हर अध्याय के बाद उसके अभ्यास प्रश्न करें। बॉक्स: पीला = टिप, बैंगनी = ट्रिक, लाल = आम गलती, नीला = मध्य प्रदेश, अध्याय रंग = पेपर में पूछा गया। रणनीति वीडियो के अनुसार: गहरा नहीं, चौड़ा; पाठ्यक्रम की हर पंक्ति कवर।</p></div>
  {"".join(f'<div class="box pyq"><span class="lbl">From the answer-sheet photos <span class="hi">· उत्तर-पत्रक की फ़ोटो से</span></span><p class="en">{inline(e)}</p><p class="hi">{inline(h)}</p></div>' for e, h in pyqs)}
  <h3 class="t"><span class="code">≡</span>Contents <span class="hi">· विषय-सूची</span></h3>
  <div class="toc">{toc}
    <div class="row"><span class="pill" style="background:#334155">★</span><div><a href="#tpractice"><b>Practice MCQs</b></a> · <a href="#toneliners"><b>One-liners</b></a><br><span class="hi">अभ्यास प्रश्न · वन-लाइनर</span></div></div>
  </div>
</section>""", chapters]
    CTX["anchor"] = None
    out.append(f'<section class="page-break u0" id="tpractice"><div class="unit" style="background:linear-gradient(120deg,#7c2d12,#4338ca)">'
               f'<div class="no">PRACTICE · {len(qs)} MCQs <span class="hi" style="display:inline;font-size:10pt">· अभ्यास प्रश्न</span></div>'
               f'<h2>Practice questions, chapter by chapter</h2><span class="hi">अध्यायवार अभ्यास प्रश्न</span>'
               f'<div class="syl">Level 1: {lv[1]} · Level 2: {lv[2]} · Level 3: {lv[3]}. '
               f'<a href="#tkey" style="text-decoration:underline">Answer key →</a></div></div>')
    cur = None
    for n, q in enumerate(qs, 1):
        u = q["sec"].split("-")[0]
        if u != cur:
            cur = u
            m = UNIT_META[u]
            out.append(f'<h3 class="t {m["cls"]}"><span class="code">{u[1:]}</span>{m["en"]} <span class="hi">· {m["hi"]}</span></h3>')
        kind = KIND.get(q["kind"])
        ktag = f'<span class="tagk">{kind[0]} <span class="hi">· {kind[1]}</span></span>' if kind else ""
        one = q["kind"] in ("stmt", "ar") or max(_optlen(o) for o in q["opts"]) > 38
        opts = "".join(f"<div>({'ABCD'[k]}) {inline(o)}</div>" for k, o in enumerate(q["opts"]))
        out.append(f'<div class="bq" id="tp-{n}"><div class="meta"><a class="num" href="#ta-{n}">{n}</a>{level_pill(q["level"])}{ktag}</div>'
                   f'<div class="qe">{inline(q["qe"])}</div><div class="qh hi">{inline(q["qh"])}</div>'
                   f'<div class="opts2{" one" if one else ""}">{opts}</div></div>')
    cells = "".join(("<tr>" if i % 10 == 0 else "") + f'<td><a href="#ta-{i + 1}">{i + 1}<b>{"ABCD"[q["ci"]]}</b></a></td>' + ("</tr>" if i % 10 == 9 else "")
                    for i, q in enumerate(qs))
    if len(qs) % 10:
        cells += "</tr>"
    out.append(f'<div class="page-break" id="tkey"></div><h3 class="t"><span class="code">✔</span>Answer key <span class="hi">· उत्तर कुंजी</span></h3>'
               f'<table class="key">{cells}</table>'
               f'<div class="score">Score <span class="hi">· अंक</span>: &nbsp; L1 ____ / {lv[1]} &nbsp;·&nbsp; L2 ____ / {lv[2]} &nbsp;·&nbsp; L3 ____ / {lv[3]} &nbsp;·&nbsp; <b>Total ____ / {len(qs)}</b></div>'
               f'<h3 class="t"><span class="code">?</span>Explanations <span class="hi">· व्याख्या</span></h3><div class="exl">')
    for n, q in enumerate(qs, 1):
        ans = re.sub(r" · [^·]*$", "", q["opts"][q["ci"]]) if q["kind"] in ("stmt", "ar") else q["opts"][q["ci"]]
        out.append(f'<div class="ex" id="ta-{n}"><a class="num" href="#tp-{n}">{n}</a> <b class="k">({"ABCD"[q["ci"]]}) {inline(ans)}</b> — {inline(q["we"])}'
                   + (f' <span class="hi">{inline(q["wh"])}</span>' if q.get("wh") else "") + f' {seclink(q["sec"], True)}</div>')
    out.append("</div></section>")
    CTX["anchor"], CTX["label"] = "toneliners", "One-liners"
    items = "".join(f"<li>{bi(x)}</li>" for x in ones)
    out.append('<section class="page-break u0" id="toneliners"><div class="unit" style="background:linear-gradient(120deg,#0f766e,#7c2d12)">'
               '<div class="no">LAST-DAY REVISION · <span class="hi" style="display:inline;font-size:10pt">अंतिम दिन का रिवीज़न</span></div>'
               f'<h2>{len(ones)} one-liners</h2><span class="hi">याद रखने योग्य वन-लाइनर</span></div><ol class="oneliners">{items}</ol></section>')
    CTX["doc"] = "p2"
    return "\n".join(out)


# ------------------------------------------------------------------ assemble
units_html = render_units()
fr = front()
pq = pyq_section()
ol = oneliner_section()
gl = glossary_section()   # last, so all refs are collected
p1_body = p1_doc()        # Paper I: travellers & books (its own chapters, glossary and back-links)
plan_body = plan_doc()    # mains strategy + 60-day plan
pa_body = simple_doc("pa", PA_FILES, PAU, PAQ, PA_ONE, PA_PYQ,
                     'GS PAPER I · PART "A" · POINTS (i)–(vi) &nbsp;|&nbsp; <span class="hi">प्रश्नपत्र I · भाग "क"</span>',
                     "Modern India &amp; Indian Society", "आधुनिक भारत एवं भारतीय समाज",
                     "Company rule to the Constitution, integration and reorganisation, Indian society, demography and MP tribes, women, population, poverty, urbanisation and globalisation: every Part A unit except the ones the strategy video says to revise from your prelims book.",
                     "कंपनी शासन से संविधान तक, एकीकरण व पुनर्गठन, भारतीय समाज, जनसांख्यिकी व मप्र जनजातियाँ, महिलाएँ, जनसंख्या, गरीबी, शहरीकरण और वैश्वीकरण।")
pc_body = simple_doc("pc", PC_FILES, PCU, PCQ, PC_ONE, PC_PYQ,
                     'GS PAPER I · PART "A" · POINT (i) &nbsp;|&nbsp; <span class="hi">प्रश्नपत्र I · भाग "क"</span>',
                     "Ancient &amp; Medieval India", "प्राचीन एवं मध्यकालीन भारत",
                     "The remaining history topics of point (i): the Harappan civilisation, the Mauryan empire, the Guptas and Harsha, Bhakti and Sufi traditions, the Vijayanagara empire and the Mughal empire, with Madhya Pradesh links. Travellers and books are in the separate Travellers PDF.",
                     "बिंदु (i) के शेष इतिहास टॉपिक: हड़प्पा सभ्यता, मौर्य साम्राज्य, गुप्त व हर्ष, भक्ति–सूफ़ी परंपराएँ, विजयनगर और मुग़ल साम्राज्य, मध्य प्रदेश संबंधों सहित।")
pd_body = simple_doc("pd", PD_FILES, PDU, PDQ, PD_ONE, PD_PYQ,
                     'GS PAPER II · PART "A" · POINTS (ii), (iii), (iv), (vi), (vii) &nbsp;|&nbsp; <span class="hi">प्रश्नपत्र II · भाग "क"</span>',
                     "Gap-Filler: Science, Technology, Environment &amp; Energy", "गैप-फ़िलर: विज्ञान, प्रौद्योगिकी, पर्यावरण व ऊर्जा",
                     "The audit of the Paper II notes against the syllabus and all 27 PYQs, and only what was missing: motion and numericals, reactions and body systems, deeper computer, robotics, AI and biotech concepts, Madhya Pradesh environment, police and energy facts, and the confused pairs behind statement questions.",
                     "पाठ्यक्रम और सभी 27 PYQ से Paper II नोट्स का ऑडिट, और केवल वही जो छूटा था: गति व संख्यात्मक, अभिक्रियाएँ व शरीर तंत्र, गहरे कंप्यूटर-रोबोटिक्स-एआई-जैव कॉन्सेप्ट, मप्र पर्यावरण-पुलिस-ऊर्जा तथ्य, भ्रमित जोड़े।")
pe_body = simple_doc("pe", PE_FILES, PEU, PEQ, PE_ONE, PE_PYQ,
                     'GS PAPER II · PART "A" · POINTS (ii), (iii), (iv), (vi), (vii) &nbsp;|&nbsp; <span class="hi">प्रश्नपत्र II · भाग "क"</span>',
                     "Predicted Questions &amp; Last Gaps", "संभावित प्रश्न और अंतिम कमियाँ",
                     "Every one of the 27 PYQs turned into the two most likely next questions, with answers and where to read them; then only the concepts that were in neither the Paper II Notes nor the Gap-Filler.",
                     "हर PYQ से दो सबसे संभावित अगले प्रश्न, उत्तर और कहाँ पढ़ें; फिर केवल वे कॉन्सेप्ट जो न मुख्य नोट्स में थे न गैप-फ़िलर में।")
pb_body = simple_doc("pb", PB_FILES, PBU, PBQ, PB_ONE, PB_PYQ,
                     'GS PAPER I · PART "B" &nbsp;|&nbsp; <span class="hi">प्रश्नपत्र I · भाग "ख"</span>',
                     "Constitution, Polity &amp; Social Justice", "संविधान, राजव्यवस्था एवं सामाजिक न्याय",
                     "Article by article, as the paper asks: the Constitution's basics, rights and duties, the Union and the States, judiciary, emergency and amendments, Panchayati Raj and municipalities, constitutional bodies, pressure groups, and welfare of vulnerable sections with MP schemes, poverty and hunger.",
                     "अनुच्छेदवार, जैसा पेपर पूछता है: संविधान की मूल बातें, अधिकार व कर्तव्य, संघ व राज्य, न्यायपालिका, आपात व संशोधन, पंचायत व नगरपालिका, संवैधानिक निकाय, दबाव समूह, कमज़ोर वर्ग, मप्र योजनाएँ, गरीबी व भूख।")
bank_body = bank_doc()
bank_ans_body = bank_doc(with_ans=True)
ca_body = ca_doc()

if errors:
    print("BUILD ERRORS:", *errors, sep="\n  ")
    sys.exit(1)
for _d, _what in (("p2", "Paper II"), ("p1", "Paper I travellers")):
    unused = [g["term"] for g in GL.values() if g["doc"] == _d and not g["refs"]]
    if unused:
        print(f"note: {len(unused)} {_what} glossary terms not linked from the notes: {', '.join(unused[:40])}")

css = (ROOT / "assets/style.css").read_text(encoding="utf-8")
notes_body = f"{fr}{units_html}{pq}{ol}{gl}"
only = next((a.split("=", 1)[1].lower() for a in sys.argv if a.startswith("--only=")), None)   # e.g. --only=current
for stem, title, body, name, body_cls, foot in [
        ("GS_Paper2_Notes", "GS Paper II Notes", notes_body, "Bilingual", "", "GS Paper II · Part A · Bilingual Notes · द्विभाषी नोट्स"),
        ("GS_Paper2_Notes", "GS Paper II Notes", notes_body, "English", "en-only", "GS Paper II · Part A · Notes (English)"),
        ("GS_Paper2_Question_Bank", "GS Paper II Question Bank", bank_body, "Bilingual", "", "GS Paper II · Question Bank · प्रश्न बैंक"),
        ("GS_Paper2_Question_Bank", "GS Paper II Question Bank", bank_body, "English", "en-only", "GS Paper II · Question Bank (English)"),
        ("GS_Paper2_Question_Bank_With_Answers", "GS Paper II Question Bank with Answers", bank_ans_body, "Bilingual", "", "GS Paper II · Question Bank with Answers · उत्तर सहित प्रश्न बैंक"),
        ("GS_Paper2_Question_Bank_With_Answers", "GS Paper II Question Bank with Answers", bank_ans_body, "English", "en-only", "GS Paper II · Question Bank with Answers (English)"),
        ("GS_Paper2_Current_Affairs", "Current Affairs 2025-26", ca_body, "Bilingual", "", "Current Affairs 2025–26 · करेंट अफ़ेयर्स प्रश्न बैंक"),
        ("GS_Paper2_Current_Affairs", "Current Affairs 2025-26", ca_body, "English", "en-only", "Current Affairs 2025–26 · Question Bank (English)"),
        ("GS_Paper2_Gap_Filler", "Paper II Gap-Filler", pd_body, "Bilingual", "", "GS Paper II · Part A · Gap-Filler · गैप-फ़िलर"),
        ("GS_Paper2_Gap_Filler", "Paper II Gap-Filler", pd_body, "English", "en-only", "GS Paper II · Part A · Gap-Filler (English)"),
        ("GS_Paper2_Predicted_Questions", "Predicted Questions and Last Gaps", pe_body, "Bilingual", "", "GS Paper II · Part A · Predicted Questions · संभावित प्रश्न"),
        ("GS_Paper2_Predicted_Questions", "Predicted Questions and Last Gaps", pe_body, "English", "en-only", "GS Paper II · Part A · Predicted Questions (English)"),
        ("GS_Paper1_Travellers", "Travellers and Books", p1_body, "Bilingual", "", "GS Paper I · Travellers' Accounts &amp; Books · यात्री व ग्रंथ"),
        ("GS_Paper1_Travellers", "Travellers and Books", p1_body, "English", "en-only", "GS Paper I · Travellers' Accounts &amp; Books (English)"),
        ("GS_Paper1_PartA_Notes", "Modern India and Indian Society", pa_body, "Bilingual", "", "GS Paper I · Part A · Modern India &amp; Society · आधुनिक भारत व समाज"),
        ("GS_Paper1_PartA_Notes", "Modern India and Indian Society", pa_body, "English", "en-only", "GS Paper I · Part A · Modern India &amp; Society (English)"),
        ("GS_Paper1_Ancient_Medieval", "Ancient and Medieval India", pc_body, "Bilingual", "", "GS Paper I · Ancient &amp; Medieval India · प्राचीन व मध्यकालीन भारत"),
        ("GS_Paper1_Ancient_Medieval", "Ancient and Medieval India", pc_body, "English", "en-only", "GS Paper I · Ancient &amp; Medieval India (English)"),
        ("GS_Paper1_PartB_Notes", "Constitution, Polity and Social Justice", pb_body, "Bilingual", "", "GS Paper I · Part B · Constitution &amp; Social Justice · संविधान व सामाजिक न्याय"),
        ("GS_Paper1_PartB_Notes", "Constitution, Polity and Social Justice", pb_body, "English", "en-only", "GS Paper I · Part B · Constitution &amp; Social Justice (English)"),
        ("GS_Mains_Plan", "Mains Strategy and 60-Day Plan", plan_body, "Bilingual", "", "MP SI Mains · Strategy &amp; 60-Day Plan · मेंस योजना"),
        ("GS_Mains_Plan", "Mains Strategy and 60-Day Plan", plan_body, "English", "en-only", "MP SI Mains · Strategy &amp; 60-Day Plan (English)")]:
    if only and only not in stem.lower():
        continue
    doc = (f'<!doctype html><html lang="hi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">'
           f'<title>{title}</title><style>{css}</style></head><body class="{body_cls}">'
           f"{body}</body></html>")
    html_path = ROOT / f"{stem}_{name}.html"
    html_path.write_text(doc, encoding="utf-8")
    if "--html-only" not in sys.argv:
        subprocess.run(["node", str(ROOT / "render.js"), str(html_path), str(html_path.with_suffix(".pdf")), foot], check=True)
print(f"built: {len(PYQS)} PYQs, {sum(len(v) for v in BANK.values())} bank questions, {len(GL)} terms, {len(SECTIONS)} sections, "
      f"{sum(len(v) for v in CA.values())} current-affairs questions ({', '.join(f'{k}:{len(v)}' for k, v in CA.items())}); "
      f"Paper I travellers: {len(P1U)} chapters, {len(TQ)} PYQs, {len(P1Q)} practice MCQs, {sum(1 for g in GL.values() if g['doc'] == 'p1')} terms")
