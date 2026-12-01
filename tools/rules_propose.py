#!/usr/bin/env python3
"""Propose coverage for RULES_INDEX rows still marked triage. Writes docs/RULES_COVERAGE_PROPOSAL.json, changes nothing else.
  python3 tools/rules_propose.py

Proposal kinds, only from what the repo text and the gates show:
  gate        a gate whose own source field cites this file AND whose subject keyword appears in the line
  review      a review-mode gate matched the same way, or the line itself names a human decision/look/listen step (no gate fits)
  owner_view  everything else, including keyword hits where the gate does not cite the file (suggestion kept in `maybe`)
The proposal never claims a gate measures a line unless the gate's source cites the file. A reviewer accepts per row.
"""
import json, re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import rules_index as ri

# gate id -> subject keywords (from the gate's own title). Unknown gate ids are skipped, so one table serves both projects.
KW = {
 # m7d-character
 'VOICE-PACING': r'atempo|silence|breath|pacing|trim', 'VOICE-UNPROCESSED': r'rubberband|formant|pitch|compressor|\bEQ\b|process',
 'VOICE-SINGLE-GEN': r'full\.mp3|one continuous|single generation|N-1|longest pause', 'SAFE-AREA-CONFIG': r'y\s?>=|1660|\b260\b|\b270\b|safe area|capTop',
 'EXPORT-SPEC': r'Mbps|yuv420p|bt709|faststart|H\.264|AAC|1080x1920|SAR', 'FPS-RULE': r'\bfps\b|frame rate', 'TEXT-OVERLAP': r'collision|overlap|glyph|\bink\b',
 'MUSIC-12DB': r'12 dB|under the voice|under_db|loudnorm', 'MUSIC-LOGGED': r'MUSIC\.md', 'NO-CHROME': r'progress bar|bottom bar|disclaimer',
 'LIPSYNC': r'lip-?sync|mouth', 'SYNC-CARDS': r'card.*spoken|spoken name', 'STYLE-VARIETY': r'enforce_style|differs?|different from the last|new theme',
 'STYLE-LOG-ROW': r'STYLE_LOG', 'BG-BESPOKE': r'bespoke', 'SHOT-PLAN': r'shot plan|real images?|real visuals', 'ASSET-QUALITY': r'logo|image quality|asset quality',
 'LAYOUT-BOTTOM': r'bleed|bottom gap|torso', 'MOTION-NO-PULSE': r'pulse', 'WORD-MEANING': r'word-meaning|opposite|meaning', 'SCRIPT-FORMAT': r'script_tts|tashkeel|long pause|script/s',
 'DELIVERY': r'14 MB|split|\bparts?\b|sha256', 'AUDIO-COMPLETE': r'truncat|last (script )?word|complete', 'AUDIO-TAIL': r'fade|tail', 'MOTION-PLAN': r'gesture|gaze|emote|react|stage',
 'ENDS-WITH-HOOK': r'ends? with|hook', 'BRIEF-APPROVED': r'approv', 'FRAME-REVIEW': r'every frame|frame range|zoom|crop', 'GAZE-EMOTE-REVIEW': r'gaze window|eye placement',
 'LISTEN-WARNS': r'listen', 'REPORT-HONEST': r'weak points|report honestly|honest',
 # reels-lab
 'STATUS-FIELD': r'الحالة|جاهز|مجدول|متأجل', 'FILE-FACTS': r'sha256|ffprobe|الهاش|المدة والحجم', 'RATING': r'تقييم|درجة', 'COVER-TWO': r'غلاف|1350',
 'FIRST-FRAME': r'الفريم الأول', 'YT-TITLE': r'عنوان يوتيوب|بديلين', 'YT-DESC': r'وصف يوتيوب', 'IG-CAPTION': r'كابشن إنستجرام', 'HASHTAGS': r'وسوم|هاشتاج|hashtag|#Shorts',
 'PINNED': r'مثبّ?ت', 'PACKAGE-STATE': r'الحزمة معتمدة|حزمة النشر|الحزمة بتتعرض', 'MEASURE-HYPOTHESIS': r'فرضية القياس', 'PUBLISH-STEPS': r'T[−-]\d+|تذكير',
 'PUBLISHED-STATE': r'منشور', 'MOVED-TO-PUBLISHED': r'published/|بيتنقل', 'PUBLISH-LOG': r'بند التسجيل|السجل', 'POST-PUBLISH-CHECKS': r'بعد النشر|موبايل حقيقي',
 'STATS-SECTION': r'video-stats', 'STATS-READS': r'قراءة|مش متاح', 'BRIEF-HEAD': r'الرقم/slug|حالة الموافقة', 'BRIEF-SECTIONS': r'هيستعمله بكرة|التسعة أقسام',
 'BRIEF-SOURCES': r'المصادر الرسمية', 'BRIEF-HOOK': r'فكرة الهوك', 'SCAN-DATE': r'trends/|مسح الترند', 'SCAN-ANGLES': r'زاوية', 'SCAN-SOURCES': r'مصدر',
 'COMPREHENSION': r'quiz|كويز', 'RULES-READ': r'اقرا|read the|files read',
}
# lines whose own text names a human decision, look or listen step: a review item, not a measurable one
HUMAN = re.compile(r"owner'?s? (opinion|approval|ok|go|view)|ask(s)? the owner|wait for his|his (go|approval|opinion)|propos|listen|look at|looked at|review|report|"
                   r"صاحب الحساب (يوافق|موافقة)|يوافق|موافقته|رأيه|اسأل|بنقترح|اقتراح|نناقش|راجع|بنقوله|بنبلغه|تقرير|بعين", re.I)


def main():
    d = json.loads(ri.INDEX.read_text(encoding='utf-8'))
    text = {(u['file'], u['hash']): u['text'] for u in ri.scan()}
    gsrc = ri.gate_sources()
    mode = {}
    pf = ri.ROOT / 'tools' / 'preflight.py'
    if pf.exists():
        for m in re.finditer(r"@gate\('([^']+)',\s*\d+,\s*'(?:[^'\\]|\\.)*',\s*'(?:[^'\\]|\\.)*',\s*'(\w+)'", pf.read_text(encoding='utf-8')): mode[m.group(1)] = m.group(2)
    out = {}
    for r in d['rows']:
        if r['coverage']['kind'] != 'triage': continue
        t = text.get((r['file'], r['hash']), r['anchor']); fname = Path(r['file']).name
        hit = [g for g, kw in KW.items() if g in gsrc and re.search(kw, t, re.I)]
        cited = [g for g in hit if fname in gsrc[g] or r['file'] in gsrc[g]]
        if cited:
            g = cited[0]; kind = 'review' if mode.get(g) == 'review' else 'gate'
            out[r['id']] = {'proposal': kind, 'id': g, 'also': cited[1:4], 'basis': f"gate {g} source cites {fname} and its subject keyword is in the line"}
        elif HUMAN.search(t):
            out[r['id']] = {'proposal': 'review', 'id': None, 'basis': 'the line names a human decision/look/listen step; no existing gate fits', 'maybe': hit[:3]}
        else:
            out[r['id']] = {'proposal': 'owner_view', 'basis': 'no gate cites this file for this subject' if hit else 'no gate, quiz or human step visible in the text', 'maybe': hit[:3]}
    c = Counter(v['proposal'] for v in out.values()); cg = Counter(v['id'] for v in out.values() if v['proposal'] in ('gate', 'review') and v.get('id'))
    (ri.ROOT / 'docs' / 'RULES_COVERAGE_PROPOSAL.json').write_text(json.dumps({'note': 'TOPIC MATCH ONLY: gate/review means the gate cites this file and its subject appears in the line. It does not mean the gate measures this exact line (most gates check one part of a topic). One reviewer pass per row before it is written into RULES_INDEX.json.', 'counts': dict(c), 'by_gate': dict(cg), 'rows': out}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
    print('triage rows', len(out), dict(c)); print('by gate', dict(cg.most_common(12)))


if __name__ == '__main__': main()
