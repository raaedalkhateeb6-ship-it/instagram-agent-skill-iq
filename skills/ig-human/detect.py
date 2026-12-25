#!/usr/bin/env python3
"""خمسة فحوص تقديرية لمدى "آلية" النص العربي. ليست كاشف ذكاء اصطناعي ولم تُعاير على بيانات."""
import argparse, json, os, re, statistics, sys
HERE = os.path.dirname(os.path.abspath(__file__))
IRAQI = set("هسه اكو ماكو شلون شنو ليش هاي هذا مو راح چان گال يگول شگد هواية كلش خوش زين بس هم دا لازم مالتي مالتك".split())
STIFF = set("سوف حيث الذي التي اللذان إن إذ لذلك كما قد يتم تقوم يعد".split())
clamp = lambda x: max(0, min(100, x))

def run(t, lex):
    w = re.findall(r"\w+", re.sub(r"[\u064B-\u065F\u0640]", "", t)); n = max(len(w), 1)
    lens = [len(s.split()) for s in re.split(r"[.!?؟\n]+", t) if len(s.split()) > 2]
    cv = statistics.pstdev(lens) / statistics.mean(lens) if len(lens) >= 4 else None
    slop = sum(len(re.findall(re.escape(e["find"]), t)) for e in lex["phrases"] + lex["words"])
    fp = sum(t.count(chr(int(c[2:], 16))) for c in lex["invisible"]) * 4 + t.count("—") * 2
    iq = sum(x in IRAQI for x in w); st = sum(x in STIFF for x in w)
    tells = sum(bool(re.search(s["regex"], t)) for s in lex["structures"])
    r = {"تنوع الجمل": 50 if cv is None else clamp((cv - .22) / .48 * 100),
         "التحديد": 50 if n < 20 else clamp((len(re.findall(r"\d+", t)) * 100 / n - .5) / 5.5 * 100),
         "العبارات المستهلكة": clamp(100 - slop * 100 / n * 25),
         "البصمة الطباعية": clamp(100 - fp * 1000 / max(len(t), 1) / 12 * 100),
         "الصوت العراقي": clamp(50 + (iq - st * 2) * 100 / n * 6 - tells * 22)}
    total = statistics.mean(r.values()) * .6 + min(r.values()) * .4
    return r, total, "PASS" if total >= 70 and min(r.values()) >= 55 else "REVIEW" if total >= 50 else "FLAGGED"

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("files", nargs="*", default=["-"]); ap.add_argument("--json", action="store_true"); a = ap.parse_args()
    lex = json.load(open(os.path.join(HERE, "slop.json"), encoding="utf-8")); out = []
    for f in a.files:
        r, t, v = run(sys.stdin.read() if f == "-" else open(f, encoding="utf-8").read(), lex)
        out.append({"source": f, "checks": {k: round(x, 1) for k, x in r.items()}, "human_score": round(t, 1), "verdict": v})
    if a.json: print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        for o in out:
            print(f"\n{o['source']}: {o['human_score']} {o['verdict']}")
            for k, x in o["checks"].items(): print(f"  {k}: {x}")
    sys.exit(0 if out[-1]["verdict"] == "PASS" else 1)

if __name__ == "__main__": main()
