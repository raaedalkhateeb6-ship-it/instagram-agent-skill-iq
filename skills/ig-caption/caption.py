#!/usr/bin/env python3
"""فاحص كابشن عربي: يعرض أول 125 حرف ويفحص الهاشتاك والطلب والكلمات المفتاحية."""
import argparse, json, re, sys
DIAC = re.compile(r"[\u064B-\u065F\u0670\u0640]")
def norm(t): return DIAC.sub("", t).translate(str.maketrans("أإآىة", "ااايه")).lower()
ASKS = {"علّق بكلمة": r"(علق|اكتب|كومنت)\w* (كلمه|بالتعليقات|بالكومنت|\")", "راسلنا": r"(راسل|دز|ابعث)\w* (رساله|خاص|النا|لي)|(بالخاص)",
        "احفظ": r"احفظ", "شارك": r"شارك|دزه (لصديق|لواحد)", "تابع": r"تابع(نا|ني|وا)?\b", "رابط البايو": r"(الرابط|اللنك).{0,12}(البايو|الحساب)"}

def analyse(text, cut=125, keywords=()):
    s = text.strip(); n = norm(s); win = s[:cut]; first = s.split("\n")[0] if s else ""
    tags = re.findall(r"(?<!\S)#\w+", s); asks = [k for k, p in ASKS.items() if re.search(norm(p), n)]
    c = []
    add = lambda name, st, d: c.append({"check": name, "status": st, "detail": d})
    add("الطول", "FAIL" if len(s) > 2200 else "PASS", f"{len(s)}/2200")
    add("السطر الأول", "FAIL" if not first or first[0] in "#@" else "WARN" if len(first) > cut else "PASS", f"{len(first)} حرف")
    add("التحديد", "PASS" if re.search(r"\d", win) else "WARN", "رقم ظاهر قبل المزيد" if re.search(r"\d", win) else "ماكو رقم بالجزء الظاهر")
    add("الهاشتاك", "FAIL" if len(tags) > 5 else "PASS", f"{len(tags)} (الحد 5)")
    links = re.findall(r"https?://\S+|www\.\S+", s)
    add("الروابط", "WARN" if links else "PASS", "الرابط بالكابشن ما ينضغط" if links else "ماكو")
    add("طلب واحد", "PASS" if len(asks) == 1 else "WARN", "، ".join(asks) or "ماكو طلب")
    kw = [k.strip() for k in keywords if k.strip()]
    if kw:
        miss = [k for k in kw if norm(k) not in n]
        add("كلمات البحث", "PASS" if not miss else "FAIL" if len(miss) == len(kw) else "WARN", "الناقص: " + "، ".join(miss) if miss else "كلها موجودة")
    st = {x["status"] for x in c}
    return {"visible": win, "truncated": len(s) > cut, "checks": c, "verdict": "FIX" if "FAIL" in st else "REVIEW" if "WARN" in st else "READY"}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("input", nargs="?", default="-")
    ap.add_argument("--truncate", type=int, default=125); ap.add_argument("--keywords", default=""); ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    raw = sys.stdin.read() if a.input == "-" else open(a.input, encoding="utf-8-sig").read()
    r = analyse(raw, a.truncate, re.split(r"[,،]", a.keywords))
    if a.json: print(json.dumps(r, ensure_ascii=False, indent=2))
    else:
        print("\nالظاهر بالفيد:\n" + "-"*40 + f"\n{r['visible']}{' ...المزيد' if r['truncated'] else ''}\n" + "-"*40)
        for x in r["checks"]: print(f"  {x['status']:<5} {x['check']}: {x['detail']}")
        print("  النتيجة:", r["verdict"])
    sys.exit(0 if r["verdict"] == "READY" else 1)

if __name__ == "__main__": main()
