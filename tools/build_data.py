#!/usr/bin/env python3
"""
RAILWAY PYQ HUB - data builder (chapterwise only)
  python tools/build_data.py --chapterwise source/RAILWAY.json

Writes
  data/index.js            small manifest (the hub reads this)
  data/chap/<code>.js      one chapter PART per file
  tools/codes.json         set id -> short code (c0001). APPEND-ONLY, never delete it:
                           saved questions are stored as  code + question id  so codes must stay stable.
After rebuilding, bump `dataVersion` in assets/config.js so browsers drop the old cache.
"""
import argparse, datetime, html, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SUBJ = {"Math": ("MATH", "Math"), "Reasoning": ("REASONING", "Reasoning"), "GK": ("GK", "GK"),
        "Science": ("SCIENCE", "Science"), "Computer": ("COMPUTER", "Computer")}
SUBJ_ORDER = ["MATH", "REASONING", "GK", "SCIENCE", "COMPUTER"]
KEEP = ("quid", "topic", "question", "options", "answer", "solution", "images")

def codes_load():
    p = os.path.join(ROOT, "tools", "codes.json")
    return p, (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {})

def code_for(codes, sid, prefix, width):
    if sid not in codes:
        n = 1 + max([int(v[1:]) for v in codes.values() if v.startswith(prefix)] or [0])
        codes[sid] = prefix + str(n).zfill(width)
    return codes[sid]

def slim_q(q, mk):
    o = {k: q[k] for k in KEEP if k in q and q[k] not in (None, "", {}, [])}
    m = q.get("marks") or {}
    if m and (m.get("correct") != mk.get("correct") or m.get("negative") != mk.get("negative")):
        o["marks"] = m
    return o

def dump_js(path, var, key, body):
    js = "window.%s=window.%s||{};window.%s[%s]=%s;" % (var, var, var, json.dumps(key),
         json.dumps(body, ensure_ascii=False, separators=(",", ":")))
    open(path, "w", encoding="utf-8").write(js)

def check(tid, key, qs, problems):
    for q in qs:
        if str(q.get("answer")) not in (q.get("options") or {}) and not (q.get("images") or {}).get("options"):
            problems.append("%s %s Q%s: answer %r not in options" % (tid, key, q.get("no"), q.get("answer")))
        if not (q.get("question") or {}).get("en"):
            problems.append("%s %s Q%s: empty question" % (tid, key, q.get("no")))

SMALL = {"on", "and", "of", "in", "the", "to", "a", "for"}
KEEP_UP = {"GK", "DI", "CI", "SI", "PQRS", "(CI)", "(DI)", "(SI)", "LCM", "HCF", "MS"}
def nice(s):
    """ALL-CAPS chapter names -> Title Case (mixed-case names are left alone)."""
    if not s.isupper(): return s
    out = []
    for i, w in enumerate(re.split(r"(\s+)", s)):
        if not w.strip() or w in KEEP_UP: out.append(w); continue
        lw = w.lower()
        out.append(lw if (i and lw in SMALL) else re.sub(r"[A-Za-z]+", lambda m: m.group(0).capitalize(), w))
    return "".join(out)

def part_no(t):
    m = re.search(r"(\d+)", (t.get("part") or {}).get("section") or t["id"][-3:])
    return int(m.group(1)) if m else 0

def build_chap(src, codes, problems):
    data = json.load(open(src, encoding="utf-8"))
    out = os.path.join(ROOT, "data", "chap"); os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.endswith(".js"): os.remove(os.path.join(out, f))
    tree = {}
    for t in data["tests"]:
        p = [html.unescape(x) for x in t["catalog"]["path"]]
        sk, sname = SUBJ.get(p[1], (p[1].upper(), p[1]))
        chapter = nice(p[2]); sub = nice(p[3]) if len(p) > 3 else ""
        mk = t["marking"]; tid = t["id"]
        skey = list(t["sections"].keys())[0]; s = t["sections"][skey]
        check(tid, skey, s["questions"], problems)
        c = code_for(codes, tid, "c", 4)
        pn = part_no(t)
        dump_js(os.path.join(out, c + ".js"), "HUB_DATA", c, {
            "id": tid, "code": c, "kind": "chap", "title": html.unescape(t["title"]), "subject": sk, "subjectName": sname,
            "chapter": chapter, "sub": sub, "part": pn, "order": [skey], "marking": mk,
            "qualifying": t.get("qualifying_sections", []),
            "sections": {skey: {"seconds": s.get("time_seconds") or 900, "questions": [slim_q(q, mk) for q in s["questions"]]}}})
        node = tree.setdefault(sk, {"key": sk, "name": sname, "chapters": {}})
        ch = node["chapters"].setdefault(chapter, {"name": chapter, "subs": {}})
        sb = ch["subs"].setdefault(sub, {"name": sub, "parts": []})
        sb["parts"].append({"c": c, "id": tid, "n": len(s["questions"]), "sec": s.get("time_seconds") or 900, "p": pn})
    res = []
    for sk in SUBJ_ORDER + [k for k in tree if k not in SUBJ_ORDER]:
        if sk not in tree: continue
        n = tree[sk]
        chs = []
        for cname in sorted(n["chapters"], key=lambda x: x.lower()):
            ch = n["chapters"][cname]
            subs = []
            for sname in sorted(ch["subs"], key=lambda x: (x != "All Mixed", x.lower())):
                sb = ch["subs"][sname]; sb["parts"].sort(key=lambda x: (x["p"], x["id"]))
                subs.append(sb)
            chs.append({"name": cname, "subs": subs})
        res.append({"key": sk, "name": n["name"], "chapters": chs})
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--chapterwise", required=True)
    a = ap.parse_args()
    cp, codes = codes_load()
    problems = []
    os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
    chap = build_chap(a.chapterwise, codes, problems)
    json.dump(codes, open(cp, "w", encoding="utf-8"), indent=0, sort_keys=True)
    idx = {"exam": "RAILWAY PYQ", "built": datetime.datetime.now().isoformat(timespec="seconds"), "mocks": [], "chap": chap}
    open(os.path.join(ROOT, "data", "index.js"), "w", encoding="utf-8").write(
        "window.HUB_INDEX=" + json.dumps(idx, ensure_ascii=False, separators=(",", ":")) + ";")
    nparts = sum(len(sb["parts"]) for s in chap for c in s["chapters"] for sb in c["subs"])
    print("chapters: %d | chapter parts: %d | data problems: %d" % (sum(len(s["chapters"]) for s in chap), nparts, len(problems)))
    for p in problems[:25]: print("  -", p)

if __name__ == "__main__":
    main()
