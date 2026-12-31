"""v2.3.3 설명서 반영 (한 번만): 구성 v2.3.3 · 수정 내용 (2.3.3 + 2.3.2 + 2.3.1)"""
import sys, pprint, json
sys.path.insert(0, 'tools')
import manual_text as m
from changelog import CHANGELOG
assert CHANGELOG[0]['ver'] == '2.3.3'
for L in ['ko', 'en', 'ja', 'zh', 'th', 'vi']:
    P = m.PAGE[L]
    for k in ['navNew', 'mainP', 'hNew', 'newIntro']: P[k] = P[k].replace('v2.3.2', 'v2.3.3')
    P['changes'] = [tx[L] for c in CHANGELOG[:3] for _, tx in c['items']]
head = open('tools/manual_text.py', encoding='utf-8').read().split('\nPAGE = {')[0]
pp = lambda o: pprint.pformat(o, width=200, sort_dicts=False)
out = head + '\nPAGE = ' + pp(m.PAGE) + '\n\n# 단계 그림 속 폰 화면 문구\nSHOT = ' + pp(m.SHOT) + '\n\n# 게임 방법: (그림 이름, 제목으로 쓸 앱 문구 키, 설명 3줄)\nHOW_KEYS = ' + repr(m.HOW_KEYS) + '\nHOW_EMOJI = ' + repr(m.HOW_EMOJI) + '\n\nHOW = ' + pp(m.HOW) + '\n'
open('tools/manual_text.py', 'w', encoding='utf-8').write(out)
with open('web/manual-i18n.js', 'w', encoding='utf-8') as f:
    f.write('// 자동 생성: tools/build_manual.py (문구 원본은 tools/manual_text.py)\n')
    o = {lg: {**m.PAGE[lg], **m.HOW[lg], 'howKeys': m.HOW_KEYS, 'howEmoji': m.HOW_EMOJI} for lg in m.PAGE}
    f.write('export const MANUAL = ' + json.dumps(o, ensure_ascii=False, indent=1) + ';\n')
print('ok', m.PAGE['ko']['hNew'])
