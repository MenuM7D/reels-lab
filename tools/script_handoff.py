#!/usr/bin/env python3
"""تسليم السكريبت الصوتي: الشكل الرسمي إجباري، ومفيش نص خام.

أمر صاحب الحساب 5 ديسمبر 2026: أي سكريبت بيتسلم لحد يتحوّل لصوت لازم يكون بالشكل الرسمي
(بلوك صوت + [long pause] بين المشاهد + جدول beats بعمود المود). النص الخام مرفوض،
حتى لو اللي طلبه قال «ابعتلي النص بس عشان ألزقه في الأداة».

  python3 tools/script_handoff.py <الملف>     # يطبع النص الجاهز للتسليم، أو يرفض ويطبع الأسباب

الرفض بيطلع بكود 1، ومابيطبعش ولا سطر من السكريبت — عشان مفيش نص خام يخرج من هنا.
التشيك نفسه اللي بوابة VOICE-SCRIPT بتستخدمه (نسخة واحدة من القاعدة).
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import preflight as pf


def voice_verdict(path):
    g = next(x for x in pf.GATES if x['id'] == 'VOICE-SCRIPT')
    return g['fn'](pf.Ctx(str(path), 'pre_publish'))


def handoff_text(text):
    """بلوك الصوت + جدول الـbeats بس، بالترتيب، من غير أي حاجة تانية."""
    m = re.search(r'(?m)^#{1,4}\s*بلوك الصوت[^\n]*$', text)
    if not m:
        return ''
    rest = text[m.end():]
    b = re.search(r'(?m)^#{1,4}\s*الـbeats[^\n]*$', rest)
    if not b:
        return text[m.start():].strip() + '\n'
    block = (text[m.start():m.end()] + rest[:b.start()]).rstrip()
    after = rest[b.end():]
    nxt = re.search(r'(?m)^#{1,4}\s', after)
    beats = after[:nxt.start()] if nxt else after
    rows = [l.rstrip() for l in beats.splitlines() if l.strip().startswith('|')]
    return block + '\n\n## الـbeats\n\n' + '\n'.join(rows) + '\n'


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if not args:
        print(__doc__)
        return 2
    path = Path(args[0])
    if not path.exists():
        print('مفيش ملف بالمسار ده:', path)
        return 2
    status, why = voice_verdict(path)
    if status != pf.PASS:
        print('مرفوض — السكريبت مش بالشكل الرسمي، ومش بيتسلم للتحويل.')
        print('الأسباب:', why)
        print('المرجع: docs/production-rules-for-character-repo.md — تسليم السكريبت الصوتي')
        return 1
    print(handoff_text(path.read_text(encoding='utf-8')), end='')
    return 0


if __name__ == '__main__':
    sys.exit(main())
