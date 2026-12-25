#!/usr/bin/env python3
"""ينظف المسودة العربية: محارف مخفية، شرطات طويلة، عبارات مستهلكة. يبقي علامات الاتجاه وZWJ للإيموجي."""
import argparse, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))

def humanize(text, lex):
    hits, urls = [], []
    def keep(m): urls.append(m.group(0)); return f"\x00{len(urls)-1}\x00"
    text = re.sub(r"https?://\S+", keep, text)
    for code in lex["invisible"]:
        ch = chr(int(code[2:], 16)); n = text.count(ch)
        if n: hits.append(f"{n}x {code}"); text = text.replace(ch, " " if code in ("U+00A0", "U+202F") else "")
    text = re.sub(r"[ \t]*[—–](?!\d)[ \t]*", "، ", text)
    for e in sorted(lex["phrases"] + lex["words"], key=lambda e: -len(e["find"])):
        p = re.compile(r"(?<!\w)([وف]?)" + re.escape(e["find"]) + r"(?!\w)")
        text, n = p.subn(lambda m: m.group(1) + e["replace"] if e["replace"] else "", text)
        if n: hits.append(f"{n}x {e['find']} -> {e['replace'] or '(حذف)'}")
    text = re.sub(r"[ \t]{2,}", " ", text)
    text = re.sub(r"(?m)^[ \t]*[،,.:؛]+[ \t]*", "", text)
    text = re.sub(r"[ \t]+([،,.؟!؛:])", r"\1", text)
    text = re.sub(r"،\s*([،.؟!])", r"\1", text)
    for i, u in enumerate(urls): text = text.replace(f"\x00{i}\x00", u)
    flags = [f"{s['name']}: {s['fix']}" for s in lex["structures"] if re.search(s["regex"], text)]
    return text.strip() + "\n", {"removed": hits, "flags": flags}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("input", nargs="?", default="-"); ap.add_argument("-o", "--out")
    ap.add_argument("--report", action="store_true"); ap.add_argument("--json", action="store_true")
    ap.add_argument("--lexicon", default=os.path.join(HERE, "slop.json")); a = ap.parse_args()
    raw = sys.stdin.read() if a.input == "-" else open(a.input, encoding="utf-8").read()
    clean, rep = humanize(raw, json.load(open(a.lexicon, encoding="utf-8")))
    if a.json: print(json.dumps({"text": clean, "report": rep}, ensure_ascii=False, indent=2)); return
    if a.out: open(a.out, "w", encoding="utf-8").write(clean)
    else: sys.stdout.write(clean)
    if a.report:
        for h in rep["removed"]: print("  تنظيف:", h, file=sys.stderr)
        for f in rep["flags"]: print("  يحتاج إعادة كتابة:", f, file=sys.stderr)

if __name__ == "__main__": main()
