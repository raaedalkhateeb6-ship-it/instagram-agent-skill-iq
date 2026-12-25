#!/usr/bin/env python3
"""مقيّم مطالع عربي/عراقي. خمس قواعد تقديرية محلية، لم تُختبر على بيانات عربية بعد. لا يتنبأ بالمشاهدات."""
import argparse, json, re, statistics, sys

DIAC = re.compile(r"[\u064B-\u065F\u0670\u0640]")
def norm(t):
    return DIAC.sub("", t).translate(str.maketrans("أإآىة", "ااايه"))
def words(t):
    return re.findall(r"[\w$%٪]+", re.sub(r"(?<=\d)[,٬](?=\d)", "", norm(t)))
def S(s): return set(norm(s).split())
def hit(w, group):
    return w in group or (w[:1] in "وفبل" and w[1:] in group) or (w[:2] == "ال" and w[2:] in group)

NUMS = S("صفر اثنين ثنين ثلاث ثلاثه اربع اربعه خمس خمسه ست سته سبع سبعه ثمان تسع عشر عشره عشرين ثلاثين خمسين ميه مية الف الاف مليون مليار نص ربع ضعف دينار دولار ورقه دفتر يومين اسبوعين شهرين سنتين ساعتين")
STAKES = S("لا مو ما محد ماكو غلط غلطة خطا خسرت خسارة تخسر كلفني كلفتني ضيعت ضاع فشل فشلت وقف بطل انتبه احذر تحذير خطر سر كذب الحقيقة قبل بس ممنوع مجاني ببلاش مشكلة ندمت اسوا بدون انطرد سرقة نصب")
IMPER = S("وقف بطل اسرق انسخ امسح جرب شوف اقرا احفظ استخدم ابني سوي اكتب دز اخذ ابدي لا تاكد دير")
YOU = S("انت انتي انتو الك الج الكم عندك عدك شغلك حسابك محلك فلوسك وقتك")
WEAK = [norm(x) for x in ["هلو","هلا","مرحبا","السلام عليكم","شلونكم","يا جماعة","اليوم راح","اليوم","بهالفيديو","في هذا الفيديو","طيب","يعني","بصراحة","خلوني","حبيت","اكو شغلة"]]
DEAL = [(r"^\s*(لا تطوف|لا تعبر|وقف السكرول|لا تسكرل|قبل لا تعبر)", "تطلب الانتباه بدل ما تستحقه."),
        (r"(بهالفيديو|في هذا الفيديو|اليوم راح (اشرح|اراويكم|احجي))", "مقدمة فيديو. احذفها وابدي بالنتيجة."),
        (r"^\s*(هلو|هلا |مرحبا|السلام عليكم|شلونكم)", "تحية بالمطلع."),
        (r"#\w", "هاشتاك بالمطلع."),
        (r"[\U0001F300-\U0001FAFF☀-➿]", "إيموجي بالمطلع.")]
CHECKS = ["الطول", "التحديد", "الرهان", "التقديم", "المخاطبة"]
ADDR_SUFFIX = re.compile(r"\w{3,}ك(م)?$")

def concrete(w): return bool(re.search(r"\d", w)) or hit(w, NUMS)
def payload(w): return concrete(w) or hit(w, STAKES)

def run(text):
    w = words(text); n = len(w); low = norm(text)
    length = 100 if 4 <= n <= 11 else max(0, 100 - (4 - n) * 25) if n < 4 else max(0, 100 - (n - 11) * 11)
    c = sum(concrete(x) for x in w)
    spec = 15 if not c else min(100, 45 + c * 30)
    s = sum(hit(x, STAKES) for x in w)
    stakes = {0: 20, 1: 70}.get(s, 100)
    pos = next((i for i, x in enumerate(w) if payload(x)), None)
    front = 30 if pos is None else 100 if pos <= 3 else 70 if pos <= 6 else 40
    if any(low.startswith(o) for o in WEAK): front = max(0, front - 30)
    if any(hit(x, YOU) for x in w): addr = 100
    elif w and w[0] in IMPER: addr = 90
    elif any(ADDR_SUFFIX.match(x) for x in w): addr = 80
    else: addr = 55
    res = {"الطول": (length, f"{n} كلمة (الأفضل 4-11)"),
           "التحديد": (spec, f"{c} رقم أو كمية"),
           "الرهان": (stakes, f"{s} كلمة توتر أو خسارة"),
           "التقديم": (front, "ماكو كلمة مهمة" if pos is None else f"أول كلمة مهمة بالموقع {pos+1}"),
           "المخاطبة": (addr, "تقديري")}
    flags = [m for p, m in DEAL if re.search(norm(p), low)]
    sc = [res[k][0] for k in CHECKS]
    total = max(0, min(100, statistics.mean(sc) * .6 + min(sc) * .4 - 15 * len(flags)))
    verdict = "قوي" if total >= 70 and min(sc) >= 55 and not flags else "مقبول" if total >= 50 else "ضعيف"
    return res, total, verdict, flags

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("input", nargs="?", default="-")
    ap.add_argument("--hook"); ap.add_argument("--json", action="store_true"); a = ap.parse_args()
    raw = a.hook or (sys.stdin.read() if a.input == "-" else open(a.input, encoding="utf-8-sig").read())
    out = []
    for line in filter(None, (l.strip() for l in raw.splitlines())):
        r, t, v, f = run(line)
        out.append({"hook": line, "score": round(t, 1), "verdict": v, "weakest": min(CHECKS, key=lambda k: r[k][0]),
                    "checks": {k: {"score": r[k][0], "detail": r[k][1]} for k in CHECKS}, "flags": f})
    if not out: sys.exit("ماكو شي ينقيّم")
    out.sort(key=lambda x: -x["score"])
    if a.json: print(json.dumps(out, ensure_ascii=False, indent=2)); return
    for o in out:
        print(f"\n{o['score']:5.1f}  {o['verdict']}  |  {o['hook']}")
        for k, c in o["checks"].items(): print(f"       {k}: {c['score']:.0f} ({c['detail']})")
        for f in o["flags"]: print(f"       مانع: {f}")
    sys.exit(0 if out[0]["score"] >= 70 else 1)

if __name__ == "__main__": main()
