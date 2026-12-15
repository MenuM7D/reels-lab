#!/usr/bin/env python3
"""معيار السكريبت السبعة — تشيكات مش صفات (أمر صاحب الحساب 15 ديسمبر 2026: «خلّص المعيار وارفعه»).

كل قاعدة هنا بتترجم لتشيك بيعدّي أو يفشل على ملف سكريبت حقيقي، والبوابة `SCRIPT-STANDARD`
في tools/preflight.py بتستخدم نفس الدالة، وtools/script_handoff.py بترفض التسليم لو فيه فشل.
نسخة واحدة من القاعدة، مستخدمة في تلات أماكن.

  python3 tools/script_standard.py <الملف>     # PASS أو قائمة المخالفات (كود خروج 1)

القواعد السبع (كل واحدة بتفشل على حاجة محددة):
  1 IDEA-EVERY-LINE    كل سطر بيجيب فكرة أو معلومة أو تحوّل. السطر اللي بيقول حاجة معروفة بيتشال.
                       التشيك: سطر مضمونه كله موجود في السطور اللي قبله (تكرار) أو سطر حشو = FAIL.
  2 SCREEN-EVERY-LINE  كل سطر ليه صورة. التشيك: صف في جدول المشاهد لكل سطر منطوق، وخانة «ملاحظة بصرية»
                       مليانة (مش «—» ولا فاضية) — إلا صفوف الكليبات الثابتة.
  3 SOURCE-EVERY-NUMBER رقم من غير مصدر أو ميزة من غير تحقق = FAIL. التشيك: فيه «## المصادر»، فيها URL،
                       كل سطر مصدر معاه تاريخ YYYY-MM-DD، ووحدة القياس بتاعة كل رقم مذكورة في المصادر،
                       و«**أساس الخبر:**» فيه تاريخ.
  4 SECONDS-NOT-WORDS  الطول بالثواني مش بالكلمات. التشيك: «**الطول:**» فيه رقم + ثانية/ثواني،
                       والطول بين 5 و180 ثانية، ومفيش طول بالكلمات بس.
  5 ATOMIC-UNITS       الوحدات الذرية مبتتقسمش. التشيك: Astra لازم معاها GPT-6.3، Opus معاها Claude،
                       Flash معاها اسم عيلتها، ورقم إصدار لوحده من غير عيلة = FAIL.
  6 CAPTION-ONE-LINE   الكابشن سطر واحد، من غير علامات ترقيم، ومابينتهيش بحرف/كلمة ربط.
  7 EPISODE-DIFFERENT  كل حلقة فكرة مختلفة مش نفس التمبلت بكلام جديد (قاعدة يوتيوب للمحتوى غير الأصيل).
                       التشيك: بصمة الحلقة (أول تلات كلمات في الهوك + نمط المشاهد + عدد الأسطر) اتقارنت
                       بكل السكريبتات التانية؛ التطابق = FAIL باسم الملف اللي اتطابقت معاه.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

DIAC = re.compile(r'[\u064B-\u0652\u0670\u0640]')
AR_DIGITS = str.maketrans('٠١٢٣٤٥٦٧٨٩', '0123456789')
WORD_RE = re.compile(r'[^\w\u0621-\u064A0-9]+')

STOP = set('''من في على عن الى إلى مع اللي هو هي ان أن انه إنه انها إنها ده دي دا كده كان كانت
مش بقى او أو ثم كل بعد قبل زي عشان علشان يعني و لا ما انا أنا انت إنت احنا إحنا هما اللي فيه فيها
الا إلا لكن بس دلوقتي هنا هناك كمان تاني لسه هو ده اللي'''.split())

# حشو ممنوع: سطر مالوش مضمون جديد (القاعدة 1)
FILLER = [
    'اهلا بيكم', 'أهلاً بيكم', 'اهلا بيك', 'تعالى نبدأ', 'تعالوا نبدأ', 'يلا بينا', 'يلا نبدأ',
    'في الفيديو ده', 'في الفيديو دا', 'في الحلقة دي', 'من غير مقدمات', 'خليك معايا', 'استنى شوية',
    'من الاخر', 'خلينا نشوف', 'هقولك حاجة', 'اسمعني كويس',
]

# وحدات القياس اللي بتحوّل الرقم لادعاء (القاعدة 3)
CLAIM_UNITS = ['جيجا', 'جيجابايت', 'ميجا', 'تيرابايت', 'باراميتر', 'بارامتر', 'كارت', 'كروت', 'كرت',
               'دولار', 'جنيه', 'يورو', 'كلمة', 'ثانية', 'دقيقة', 'ساعة', 'يوم', 'شهر', 'سنة',
               'مليون', 'مليار', 'ترليون', 'تريليون', 'بليون', 'نسبة', 'فريم', 'صورة', 'صور', 'سؤال']

NUMBER_WORDS = ['مية', 'ميه', 'مائة', 'ميتين', 'مئتين', 'ألف', 'الف', 'مليون', 'مليار', 'بليون',
                'ترليون', 'تريليون', 'نص', 'ربع', 'تلات', 'تلاتة', 'ثلاثة', 'اربع', 'أربع', 'خمس',
                'خمسة', 'ست', 'ستة', 'سبع', 'سبعة', 'تمان', 'تمانية', 'تسع', 'تسعة', 'عشر', 'عشرة',
                'عشرين', 'تلاتين', 'ثلاثين', 'اربعين', 'أربعين', 'خمسين', 'ستين', 'سبعين', 'تمانين',
                'تسعين', 'واحد', 'اتنين', 'اثنين', 'مية']

# الوحدات الذرية: التوكن الصح والرفيق اللي لازم يظهر معاه في نفس السطر (القاعدة 5)
ATOMIC = [
    ('Astra', ['GPT-6.3', 'GPT 6.3']),
    ('Sol', ['GPT-6.2', 'GPT 6.2']),
    ('Opus', ['Claude']),
    ('Skydive', ['OpenAI']),
    ('Explore', ['Claude']),
    ('Ember', ['Muse', 'Meta']),
    ('Nano Banana', []),
    ('V4.1-Flash', ['DeepSeek']),
]
FAMILIES = ['Gemini', 'GPT', 'Claude', 'DeepSeek', 'Qwen', 'Llama', 'Grok', 'Mistral', 'Veo', 'Muse']

# الوحدة اللي في السكريبت ومقابلها في سطر المصدر (عشان المصادر بتتكتب لاتيني في الغالب)
UNIT_SYNONYMS = {
    'جيجا': ['جيجا', 'gb'], 'جيجابايت': ['جيجابايت', 'gb'], 'ميجا': ['ميجا', 'mb'],
    'تيرابايت': ['تيرابايت', 'tb'], 'باراميتر': ['باراميتر', 'بارامتر', 'parameter', 'params'],
    'بارامتر': ['باراميتر', 'بارامتر', 'parameter', 'params'],
    'كارت': ['كارت', 'كروت', 'gpu', 'gb300', 'b200', 'h100'], 'كروت': ['كروت', 'كارت', 'gpu', 'gb300', 'b200', 'h100'],
    'كرت': ['كرت', 'كروت', 'gpu'], 'دولار': ['دولار', 'usd', '$'], 'جنيه': ['جنيه', 'egp'],
    'يورو': ['يورو', 'eur'], 'كلمة': ['كلمة', 'words'], 'ثانية': ['ثانية', 'ثواني', 'sec'],
    'دقيقة': ['دقيقة', 'دقايق', 'min'], 'مليون': ['مليون', 'm '], 'مليار': ['مليار', 'b '],
    'ترليون': ['ترليون', 't '], 'تريليون': ['تريليون', 't '], 'فريم': ['فريم', 'fps'],
}
DATE_OK = re.compile(r'\d{4}-\d{2}-\d{2}|\d{1,2}\s+(?:يناير|فبراير|مارس|أبريل|ابريل|مايو|يونيو|يوليو|أغسطس|اغسطس|سبتمبر|أكتوبر|اكتوبر|نوفمبر|ديسمبر)\s+20\d\d')

CONNECTORS = ['و', 'أو', 'او', 'ثم', 'لكن', 'بس', 'يعني', 'عشان', 'علشان', 'زي', 'كمان', 'كده', 'لأن',
              'لان', 'حتى', 'مثل', 'إلا', 'الا']
PUNCT = set('.،!؟:؛,"\'-–—()[]{}«»…')


def norm(t):
    t = DIAC.sub('', t).translate(AR_DIGITS)
    t = WORD_RE.sub(' ', t)
    return ' '.join(t.split()).lower()


def content_words(line):
    return [w for w in norm(line).split() if w not in STOP and len(w) > 1]


def lines_of_voice(text):
    """سطور المشاهد من قسم «نص/بلوك الصوت» (نفس تقسيم بوابة VOICE-SCRIPT)."""
    m = re.search(r'(?m)^#{1,4}\s*(?:بلوك|نص)\s*الصوت[^\n]*$', text)
    if not m:
        return []
    rest = text[m.end():]
    nxt = re.search(r'(?m)^#{1,4}\s', rest)
    blk = rest[:nxt.start()] if nxt else rest
    out = []
    for l in blk.splitlines():
        s = l.strip()
        if s.startswith('|'):
            break
        if s and not s.startswith(('```', '>')):
            out.append(s)
    return [l for l in out if l != '[long pause]']


def beats_rows(text):
    """صفوف جدول المشاهد. بتتعرف الأعمدة من العنوان: «نص الصوت» لو موجود، «ملاحظة بصرية/الصورة»، «المود».
    جدول قديم من غير عمود نص (السطر/الصورة/المود) بيتقري بالترتيب: صف لكل سطر منطوق."""
    all_lines = text.splitlines()
    hi = next((i for i, l in enumerate(all_lines)
               if l.strip().startswith('|') and ('المود' in l or 'موود' in l)), None)
    if hi is None:
        return []
    head = [c.strip() for c in all_lines[hi].strip().strip('|').split('|')]

    def idx(*needles):
        for i, h in enumerate(head):
            if any(n in h for n in needles):
                return i
        return None

    vi, si, mi = idx('نص الصوت', 'السطر المنطوق'), idx('بصرية', 'الصورة', 'فيجوال'), idx('المود', 'موود')
    rows = []
    for l in all_lines[hi + 1:]:
        s_ = l.strip()
        if not s_.startswith('|'):
            break
        if re.match(r'^\|[-\s|]+\|$', s_):
            continue
        cells = [c.strip() for c in s_.strip('|').split('|')]
        if len(cells) < 2:
            continue
        rows.append({
            'n': cells[0],
            'voice': cells[vi] if vi is not None and vi < len(cells) else '',
            'visual': cells[si] if si is not None and si < len(cells) else '',
            'mood': cells[mi] if mi is not None and mi < len(cells) else '',
        })
    return rows


def section(text, *heads):
    for h in heads:
        m = re.search(r'(?m)^#{1,4}\s*' + h + r'[^\n]*$', text)
        if not m:
            continue
        rest = text[m.end():]
        nxt = re.search(r'(?m)^#{1,4}\s', rest)
        return rest[:nxt.start()] if nxt else rest
    return ''


def fenced_or_lines(block):
    m = re.search(r'```[^\n]*\n(.*?)```', block, re.S)
    body = m.group(1) if m else block
    return [l.strip() for l in body.splitlines() if l.strip()]


def caption(text):
    """كابشن إنستجرام: حقل «**كابشن إنستجرام:**» أو «**إنستجرام (الكابشن):**»."""
    m = re.search(r'(?m)^[-*]?[ \t]*\*\*(?:كابشن إنستجرام|إنستجرام \(الكابشن\))[^*]*\*\*[ \t]*:?[ \t]*(.*)$', text)
    if not m:
        return None
    inline = (m.group(1) or '').strip()
    if inline:
        return [inline]
    rest = text[m.end():]
    stop = re.search(r'(?m)^[-*]?\s*\*\*|^#{1,4}\s', rest)
    block = rest[:stop.start()] if stop else rest
    return fenced_or_lines(block)


def _bare(tok):
    """بيشيل «و» العطف الملزوقة في أول الكلمة (وخمسين → خمسين) عشان الأرقام المصرية تتقري."""
    return tok[1:] if tok.startswith('و') and len(tok) > 2 else tok


def claims_in(line):
    """أرقام + وحدة قياس (جوه 3 كلمات من بعض) = ادعاء محتاج مصدر."""
    toks = norm(line).split()
    bare = [_bare(t) for t in toks]
    units = {norm(u) for u in CLAIM_UNITS}
    nums = {norm(w) for w in NUMBER_WORDS}
    out = []
    for i, t in enumerate(bare):
        if not (t in nums or re.fullmatch(r'\d+(?:[.,]\d+)?', t)):
            continue
        for j in range(i + 1, min(i + 4, len(bare))):
            if bare[j] in units:
                out.append(f'{t} {bare[j]}')
                break
    return sorted(set(out))


def rule1(lines):
    bad = []
    seen = set()
    for i, line in enumerate(lines, 1):
        n = norm(line)
        if not content_words(line):
            bad.append(f'سطر {i}: مفيش فيه مضمون («{line[:40]}»)')
            continue
        if any(f in n for f in FILLER):
            bad.append(f'سطر {i}: حشو («{line[:40]}»)')
            continue
        cw = set(content_words(line))
        if seen and cw <= seen:
            bad.append(f'سطر {i}: مفيش فكرة جديدة — كل كلماته اتقالت قبله («{line[:40]}»)')
        else:
            for j in range(1, i):
                prev = set(content_words(lines[j - 1]))
                if prev and len(cw & prev) / len(cw | prev) >= 0.6:
                    bad.append(f'سطر {i}: إعادة صياغة لسطر {j} («{line[:40]}»)')
                    break
        seen |= cw
    return bad


def rule2(lines, rows):
    bad = []
    if not rows:
        return ['مفيش جدول مشاهد (المطلوب: صف لكل سطر منطوق بخانة ملاحظة بصرية)']
    positional = not any(r['voice'] for r in rows)
    if positional and len(rows) < len(lines):
        bad.append(f'جدول المشاهد فيه {len(rows)} صف لـ{len(lines)} سطر منطوق — في سطر بلا صورة')
    rv = [norm(r['voice']) for r in rows]
    for i, line in enumerate(lines, 1):
        n = norm(line)
        if positional:
            hit = rows[i - 1] if i - 1 < len(rows) else None
        else:
            hit = next((r for r, t in zip(rows, rv) if n and (n in t or t in n or n[:25] == t[:25])), None)
        if hit is None:
            bad.append(f'سطر {i}: مالوش صف في جدول المشاهد («{line[:40]}»)')
            continue
        vis = hit['visual'].strip()
        fixed = hit['voice'].strip().startswith(('—', '-', '–')) or 'ثابت' in hit['voice']
        if not vis or vis in ('—', '-', '–', '؟', '?') or norm(vis) in ('مش محدد', 'لسه'):
            if not fixed:
                bad.append(f'سطر {i}: خانة الصورة فاضية — السطر بلا صورة («{line[:40]}»)')
    return bad


def rule3(text, lines, rows):
    bad = []
    src = section(text, 'المصادر', 'مصادر')
    claims = []
    for i, line in enumerate(lines, 1):
        for c in claims_in(line):
            claims.append((i, c))
    basis = re.search(r'\*\*أساس الخبر[^*]*\*\*[:\s]*(.*)', text)
    if claims and not src.strip():
        return ['فيه أرقام من غير قسم «## المصادر»: ' + '، '.join(c for _, c in claims[:4])]
    if claims:
        urls = re.findall(r'https?://\S+', src)
        if not urls:
            bad.append('قسم المصادر مفيهوش ولا URL')
        src_lines = [l for l in src.splitlines() if 'http' in l]
        for l in src_lines:
            if not DATE_OK.search(l):
                bad.append(f'سطر مصدر من غير تاريخ YYYY-MM-DD: «{l.strip()[:50]}»')
                break
        ns = norm(src)
        for i, c in claims:
            unit = norm(c.split()[-1])
            syns = [norm(x) for x in UNIT_SYNONYMS.get(c.split()[-1], [c.split()[-1]])]
            if unit and not any(re.search(r'\b' + re.escape(x) + r'\b', ns) for x in syns):
                bad.append(f'سطر {i}: الرقم «{c}» مالوش أصل في المصادر (الوحدة «{c.split()[-1]}» مش مذكورة)')
    if not basis or not basis.group(1).strip():
        bad.append('«**أساس الخبر:**» مش مكتوب')
    elif not (DATE_OK.search(basis.group(1)) or re.search(r'https?://', basis.group(1))):
        bad.append('«**أساس الخبر:**» من غير تاريخ أو لينك — مفيش تحقق')
    return bad


def rule4(text):
    m = re.search(r'\*\*الطول[^*]*\*\*[:\s]*(.*)', text)
    if not m:
        return ['«**الطول:**» مش مكتوب — الطول بالثواني إلزامي']
    v = m.group(1).strip().translate(AR_DIGITS)
    bad = []
    secs = re.findall(r'(\d+)\s*(?:ثانية|ثواني|ث\b|sec)', v)
    if not secs:
        bad.append(f'الطول مش بالثواني («{v[:60]}») — الكلمات مش مقياس')
    else:
        n = int(secs[0])
        if not 5 <= n <= 180:
            bad.append(f'الطول {n} ثانية بره المدى المسموح (5–180)')
    if 'كلمة' in v and not secs:
        bad.append('الطول محسوب بالكلمات بس')
    return bad


def delivered_scope(text):
    """النص اللي بيتسلّم فعلاً: السطور المنطوقة + جدول المشاهد + الكابشن + عنوان يوتيوب.
    عناوين الملف وسطور الحسابات (الطول/عدّ الكلام/أساس الخبر) مش نص بيتسلّم."""
    out = list(lines_of_voice(text))
    for r in beats_rows(text):
        out += [r['voice'], r['visual']]
    out += (caption(text) or [])
    m = re.search(r'(?m)^[-*]?\s*\*\*يوتيوب \(العنوان\)[^*]*\*\*[:\s]*(.*)$', text)
    if m and m.group(1).strip():
        out.append(m.group(1).strip())
    return [l for l in out if l and not l.strip().startswith('#')]


def rule5(text):
    bad = []
    scope = delivered_scope(text)
    whole = norm(' \n '.join(scope))
    for token, needs in ATOMIC:
        if not re.search(r'(?<![A-Za-z0-9-])' + re.escape(norm(token)) + r'(?![A-Za-z0-9-])', whole):
            continue
        miss = [x for x in needs if norm(x) not in whole]
        if miss:
            bad.append(f'وحدة ذرية مقسومة: «{token}» اتقال من غير {"/".join(miss)} في أي مكان')
    for line in scope:
        n = norm(line)
        for fam in FAMILIES:
            if re.search(r'(?<![A-Za-z0-9-])' + re.escape(norm(fam)) + r'(?![A-Za-z0-9-])', n) and not re.search(
                    re.escape(norm(fam)) + r'[\s-]?\d', n):
                bad.append(f'عيلة من غير إصدار: «{fam}» لوحدها — «{line[:50]}»')
        for m in re.finditer(r'(?<![A-Za-z0-9.-])(\d+\.\d+)(?![A-Za-z0-9-])', line):
            if not any(norm(f) in n for f in FAMILIES):
                bad.append(f'إصدار لوحده من غير عيلة: «{m.group(1)}» — «{line[:50]}»')
    return bad


def rule6(text):
    cap = caption(text)
    if cap is None:
        return ['كابشن إنستجرام مش موجود — مفيش سطر كابشن يتفحص']
    bad = []
    if len(cap) != 1:
        bad.append(f'الكابشن {len(cap)} سطر — المطلوب سطر واحد')
    line = ' '.join(cap) if cap else ''
    hit = sorted({ch for ch in line if ch in PUNCT})
    if hit:
        bad.append('الكابشن فيه علامات ترقيم: ' + ' '.join(hit))
    words = [w for w in norm(line).split() if w]
    if words and words[-1] in [norm(c) for c in CONNECTORS]:
        bad.append(f'الكابشن بينتهي بكلمة ربط («{words[-1]}»)')
    return bad


def fingerprint(text):
    lines = lines_of_voice(text)
    rows = beats_rows(text)
    hook = ' '.join(content_words(lines[0])[:3]) if lines else ''
    moods = ','.join(norm(r['mood'])[:6] for r in rows)
    return {'hook': hook, 'moods': moods, 'n': len(lines)}


def rule7(text, self_path=None, peers=None):
    """مقارنة الحلقة بكل السكريبتات التانية. ملفات الاختبار (اللي بتبدأ بـ_) مش حلقات، فمش بتتقارن."""
    me = fingerprint(text)
    bad = []
    if peers is None:
        peers = []
        for pat in ('scripts/*.md', 'queue/*.md'):
            for p in sorted(ROOT.glob(pat)):
                if p.name.startswith('_'):
                    continue
                try:
                    peers.append((p.name, p.read_text(encoding='utf-8'), p))
                except OSError:
                    pass
    for name, t, p in peers:
        if self_path and p is not None and Path(self_path).resolve() == Path(p).resolve():
            continue
        if 'نص الصوت' not in t and 'بلوك الصوت' not in t:
            continue
        f = fingerprint(t)
        if me['hook'] and f['hook'] == me['hook']:
            bad.append(f'نفس فتحة الهوك بتاعة {name} («{me["hook"]}») — نفس التمبلت بكلام جديد')
        elif f['n'] == me['n'] and f['moods'] and f['moods'] == me['moods']:
            bad.append(f'نفس بنية المشاهد والمود بتاعة {name} ({me["n"]} مشهد) — نفس التمبلت بكلام جديد')
    return bad


RULES = [
    ('1-IDEA-EVERY-LINE', 'كل سطر بيجيب فكرة/معلومة/تحوّل'),
    ('2-SCREEN-EVERY-LINE', 'كل سطر ليه صورة'),
    ('3-SOURCE-EVERY-NUMBER', 'مفيش رقم بلا مصدر ولا ميزة بلا تحقق'),
    ('4-SECONDS-NOT-WORDS', 'الطول بالثواني'),
    ('5-ATOMIC-UNITS', 'الوحدات الذرية مبتتقسمش'),
    ('6-CAPTION-ONE-LINE', 'الكابشن سطر واحد بلا ترقيم ولا ربط في آخره'),
    ('7-EPISODE-DIFFERENT', 'كل حلقة فكرة مختلفة'),
]


def check_text(text, path=None, peers=None):
    """يرجع (list of (rule_id, message)) — فاضية يعني الملف عدّى المعيار كله."""
    lines = lines_of_voice(text)
    rows = beats_rows(text)
    if not lines:
        return [('0-NO-SCRIPT', 'مفيش قسم «نص الصوت» — مفيش سكريبت يتفحص')]
    out = []
    for rid, msgs in (
        ('1-IDEA-EVERY-LINE', rule1(lines)),
        ('2-SCREEN-EVERY-LINE', rule2(lines, rows)),
        ('3-SOURCE-EVERY-NUMBER', rule3(text, lines, rows)),
        ('4-SECONDS-NOT-WORDS', rule4(text)),
        ('5-ATOMIC-UNITS', rule5(text)),
        ('6-CAPTION-ONE-LINE', rule6(text)),
        ('7-EPISODE-DIFFERENT', rule7(text, path, peers)),
    ):
        out += [(rid, m) for m in msgs]
    return out


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    p = Path(argv[1])
    text = p.read_text(encoding='utf-8')
    bad = check_text(text, p)
    if not bad:
        print(f'SCRIPT-STANDARD: PASS — {len(lines_of_voice(text))} سطر، 7 قواعد')
        return 0
    print('SCRIPT-STANDARD: FAIL')
    for rid, msg in bad:
        print(f'  [{rid}] {msg}')
    return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv))
