#!/usr/bin/env python3
"""تسليم السكريبت الصوتي: الشكل الرسمي إجباري، ومفيش نص خام.

أمر صاحب الحساب 5 ديسمبر 2026: أي سكريبت بيتسلم لحد يتحوّل لصوت لازم يكون بالشكل الرسمي
(بلوك صوت + [long pause] بين المشاهد + جدول beats بعمود المود). النص الخام مرفوض،
حتى لو اللي طلبه قال «ابعتلي النص بس عشان ألزقه في الأداة».

  python3 tools/script_handoff.py <الملف>            # السطور والفواصل بس، جاهزة للنسخ (مفيش عنوان ولا beats ولا كلام حواليهم)
  python3 tools/script_handoff.py <الملف> --beats    # جدول المشاهد لوحده (للصورة والمود)

`[long pause]` تاج تنسيق في ElevenLabs v3، مش كلام بيتقال: بيتفضل في النص اللي بيتسلّم زي ما هو،
وممنوع يتشال قبل التحويل. الأداة بتطبع البلوك كامل بالفواصل.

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


def spoken_lines(text):
    """سطور النص المنطوق من البلوك (بالفواصل)، من غير أسوار كود ولا ملاحظات."""
    m = re.search(r'(?m)^#{1,4}\s*(?:بلوك|نص)\s*الصوت[^\n]*$', text)
    if not m:
        return []
    rest = text[m.end():]
    nxt = re.search(r'(?m)^#{1,4}\s', rest)
    block = rest[:nxt.start()] if nxt else rest
    out = []
    for l in block.splitlines():
        s = l.rstrip()
        if s.strip().startswith('|'):
            break
        if s.strip() and not s.strip().startswith(('```', '>')):
            out.append(s)
    return out


def beats_rows(text):
    """صفوف جدول المشاهد زي ما هي (للصورة والمود، مش للنسخ في الأداة)."""
    all_lines = text.splitlines()
    hi = next((i for i, l in enumerate(all_lines)
               if l.strip().startswith('|') and ('المود' in l or 'موود' in l)), None)
    if hi is None:
        return []
    rows = []
    for l in all_lines[hi:]:
        s = l.strip()
        if not s.startswith('|'):
            break
        rows.append(s)
    return rows


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    want_beats = '--beats' in sys.argv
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
    # معيار السكريبت السبعة (أمر صاحب الحساب 15 ديسمبر 2026): التسليم بيتقفل عليه كمان،
    # بنفس دالة البوابة — ملف بيعدّي الشكل ويفشل المعيار مايتسلمش.
    import script_standard as ss
    bad = ss.check_text(path.read_text(encoding='utf-8'), path)
    if bad:
        print('مرفوض — السكريبت مش مطابق لمعيار السكريبت السبعة، ومش بيتسلم للتحويل.')
        for rid, msg in bad:
            print(f'  [{rid}] {msg}')
        print('المرجع: docs/script-standard.md')
        return 1
    text = path.read_text(encoding='utf-8')
    if want_beats:
        print('\n'.join(beats_rows(text)))
        return 0
    # وضع التسليم: السطور والفواصل بس — مفيش عنوان ولا جدول ولا أي كلام حواليهم (اتأكد منه بنفسه 5 ديسمبر 2026)
    print('\n\n'.join(spoken_lines(text)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
