#!/usr/bin/env python3
"""يحوّل سكربت الريلز إلى جدول لقطات بتوقيت تقديري. قِس سرعتك ومررها بـ --wpm."""
import argparse, json, re, sys
from hookscore import words, concrete

def split(raw, wps):
    out = []
    for line in filter(None, (l.strip() for l in raw.splitlines())):
        if len(words(line)) / wps <= 6: out.append(line); continue
        buf = ""
        for p in (x.strip() for x in re.findall(r"[^.!?؟]+[.!?؟]*", line)):
            if not p: continue
            if buf and len(words(buf + " " + p)) / wps > 4: out.append(buf); buf = p
            else: buf = (buf + " " + p).strip()
        if buf: out.append(buf)
    return out

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("input", nargs="?", default="-")
    ap.add_argument("--wpm", type=float, default=130); ap.add_argument("--target", type=float)
    ap.add_argument("--json", action="store_true"); a = ap.parse_args()
    raw = sys.stdin.read() if a.input == "-" else open(a.input, encoding="utf-8-sig").read()
    wps = a.wpm / 60; beats = split(raw, wps)
    if not beats: sys.exit("السكربت فارغ")
    rows, t = [], 0.0
    for b in beats:
        d = len(words(b)) / wps
        rows.append({"start": round(t, 1), "dur": round(d, 1), "text": b, "concrete": any(map(concrete, words(b)))}); t += d
    notes = []
    if rows[0]["dur"] > 3: notes.append(f"المطلع {rows[0]['dur']} ثانية، قصّره إلى {int(3*wps)} كلمات.")
    long = [str(i+1) for i, r in enumerate(rows) if r["dur"] > 4]
    if long: notes.append(f"اللقطات {'، '.join(long)} أطول من 4 ثواني: قسّمها أو غيّر الصورة.")
    run = 0
    for i, r in enumerate(rows):
        run = 0 if r["concrete"] else run + 1
        if run == 3: notes.append(f"اللقطات {i-1}-{i+1} بدون أي رقم أو كمية.")
    loop = {w for w in words(rows[0]["text"]) if len(w) > 3} & set(words(rows[-1]["text"]))
    notes.append(f"الحلقة موجودة: {'، '.join(sorted(loop))}" if loop else "ماكو حلقة: كرر كلمة من المطلع بآخر سطر.")
    if a.target:
        d = t - a.target
        notes.append("الطول مناسب." if abs(d) <= a.target * .1 else f"{'أطول' if d > 0 else 'أقصر'} من الهدف بـ {abs(d):.1f} ثانية.")
    if a.json: print(json.dumps({"total_seconds": round(t, 1), "beats": rows, "notes": notes}, ensure_ascii=False, indent=2)); return
    print(f"\nجدول اللقطات | ~{t:.1f} ثانية بسرعة {a.wpm:.0f} كلمة/دقيقة")
    for r in rows: print(f"  {r['start']:5.1f}  [{r['dur']:4.1f}ث]  {r['text']}")
    for n in notes: print("  -", n)

if __name__ == "__main__": main()
