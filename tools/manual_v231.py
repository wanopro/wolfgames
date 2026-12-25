"""v2.3.1 설명서 반영 (한 번만): 숫자 맞추기 3번째 줄(두 번 톡톡 규칙) · 1번째 줄(랜덤) · 구성 v2.3.1 · 수정 내용"""
import sys, pprint, json
sys.path.insert(0, 'tools')
import manual_text as m
from changelog import CHANGELOG
L6 = ['ko', 'en', 'ja', 'zh', 'th', 'vi']
assert CHANGELOG[0]['ver'] == '2.3.1'
STEP3 = {
 'ko': '가운데 숫자가 나온 사람은 빨갛게 <b>당첨! 💀</b> — 벌칙. 당첨자가 나왔으면 <b>두 번 톡톡</b> → 새 숫자로 다음 판, 아무도 안 나왔으면 <b>두 번 톡톡</b> → 같은 숫자로 이어서. 위 🔄 새 숫자는 언제든 새 숫자.',
 'en': "Whoever rolls the middle number turns red: <b>You're it! 💀</b> — penalty. If someone is it, <b>double-tap</b> → next round with a new number; if no one rolled it, <b>double-tap</b> → keep going with the same number. 🔄 New number at the top changes it any time.",
 'ja': '真ん中の数字が出た人は赤く<b>当たり！💀</b> — 罰ゲーム。当たりが出たら<b>2回トントン</b> → 新しい数字で次へ、誰も出なければ<b>2回トントン</b> → 同じ数字で続ける。上の 🔄 新しい数字はいつでも数字を変えます。',
 'zh': '掷出中间数字的人变红 <b>中招！💀</b> — 受罚。有人中招时<b>连点两下</b> → 换新数字下一局；没人中招时<b>连点两下</b> → 用同一个数字继续。上方 🔄 换数字随时可以换。',
 'th': 'ใครได้เลขตรงกลางจะเป็นสีแดง <b>โดน! 💀</b> — โดนทำโทษ ถ้ามีคนโดนแล้ว <b>แตะสองครั้ง</b> → รอบใหม่ด้วยเลขใหม่ ถ้ายังไม่มีใครโดน <b>แตะสองครั้ง</b> → เล่นต่อด้วยเลขเดิม ปุ่ม 🔄 เลขใหม่ ด้านบนเปลี่ยนเลขได้ทุกเมื่อ',
 'vi': 'Ai ra đúng số ở giữa sẽ đỏ lên <b>Dính! 💀</b> — bị phạt. Có người dính thì <b>chạm hai lần</b> → ván mới với số mới; chưa ai dính thì <b>chạm hai lần</b> → tiếp tục với số cũ. Nút 🔄 Số mới ở trên đổi số bất cứ lúc nào.',
}
RAND = {'ko': ' 랜덤은 위에 큰 주사위가 돌다가 세 번 깜빡이고 멈춰요.', 'en': ' With Random, a big die spins on top and blinks three times when it stops.',
        'ja': ' ランダムは上の大きなサイコロが回って、3回点滅して止まります。', 'zh': ' 随机时上方大骰子会转动，闪三下后停下。',
        'th': ' ถ้าสุ่ม ลูกเต๋าใหญ่ด้านบนจะหมุนแล้วกะพริบสามครั้งก่อนหยุด', 'vi': ' Khi chọn ngẫu nhiên, xúc xắc to phía trên sẽ quay rồi nháy ba lần khi dừng.'}
ks = [k[0] for k in m.HOW_KEYS]; i = ks.index('how-nmatch')
for L in L6:
    st = m.HOW[L]['steps'][i]; st[2] = STEP3[L]
    if RAND[L].strip() not in st[0]: st[0] = st[0] + RAND[L]
    P = m.PAGE[L]
    for k in ['navNew', 'mainP', 'hNew', 'newIntro']: P[k] = P[k].replace('v2.3', 'v2.3.1') if 'v2.3.1' not in P[k] else P[k]
    P['changes'] = [tx[L] for c in CHANGELOG[:2] for _, tx in c['items']]
head = open('tools/manual_text.py', encoding='utf-8').read().split('\nPAGE = {')[0]
pp = lambda o: pprint.pformat(o, width=200, sort_dicts=False)
out = head + '\nPAGE = ' + pp(m.PAGE) + '\n\n# 단계 그림 속 폰 화면 문구\nSHOT = ' + pp(m.SHOT) + '\n\n# 게임 방법: (그림 이름, 제목으로 쓸 앱 문구 키, 설명 3줄)\nHOW_KEYS = ' + repr(m.HOW_KEYS) + '\nHOW_EMOJI = ' + repr(m.HOW_EMOJI) + '\n\nHOW = ' + pp(m.HOW) + '\n'
open('tools/manual_text.py', 'w', encoding='utf-8').write(out)
with open('web/manual-i18n.js', 'w', encoding='utf-8') as f:
    f.write('// 자동 생성: tools/build_manual.py (문구 원본은 tools/manual_text.py)\n')
    o = {lg: {**m.PAGE[lg], **m.HOW[lg], 'howKeys': m.HOW_KEYS, 'howEmoji': m.HOW_EMOJI} for lg in m.PAGE}
    f.write('export const MANUAL = ' + json.dumps(o, ensure_ascii=False, indent=1) + ';\n')
print('ok', m.PAGE['ko']['hNew'], len(m.PAGE['ko']['changes']))
