# مهارات إنستغرام لـ Claude (نسخة عراقية)

نسخة معربة من [instagram-agent-skill](https://github.com/Jakeschincariol/instagram-agent-skill) لمؤلفه Jake Schincariol، برخصة MIT.

13 مهارة: ig-reel، ig-viral، ig-caption، ig-carousel، ig-story، ig-profile، ig-plan، ig-human، ig-comment، ig-reply، ig-dm، ig-repurpose، ig-audit.

## التثبيت (Claude Code)
```bash
cp -r skills/ig-* ~/.claude/skills/
mkdir -p ~/.claude/instagram && cp templates/voice.md ~/.claude/instagram/
```
انسخ المجلدات مجتمعة: beats.py وswipe.py يستوردان hookscore.py من ig-reel. تحتاج Python 3.

## حدود معروفة (دين تقني)
- تقييم المطالع و"الأنسنة" قواعد تقديرية **لم تُختبر على محتوى عربي**. أرقام الدقة بالمشروع الأصلي لا تنطبق هنا.
- سرعة الإلقاء الافتراضية 130 كلمة بالدقيقة تقدير. قِس سرعتك ومررها بـ `--wpm`.
- أنماط تصنيف الصيغ (match) مبنية على الأمثلة لا على نصوص حقيقية.
- قائمة العبارات المستهلكة أصغر من الأصلية.
- ملفات SKILL.md مختصرة ومكيفة، وليست ترجمة حرفية للأصل.
- أدوات Python أعيدت كتابتها أبسط من الأصل (فحوص وخيارات أقل).
- بعض مخرجات swipe.py ما زالت بالإنكليزي.
