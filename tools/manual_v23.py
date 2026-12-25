"""v2.3 설명서 반영 (cwd = 저장소, 한 번만): 🔮 숫자 맞추기 게임 방법 추가 · 손가락선택 두 번 톡톡 · 회화 발음 · 구성 v2.3"""
import sys, pprint
sys.path.insert(0, 'tools')
import manual_text as m
from changelog import CHANGELOG
L6 = ['ko', 'en', 'ja', 'zh', 'th', 'vi']
assert CHANGELOG[0]['ver'] == '2.3'
NEW = {
 'ko': '🆕 v2.3: 🔮 숫자 맞추기 · 🗣️ 회화 발음 표기 · ☝️ 손가락선택 두 번 톡톡',
 'en': '🆕 v2.3: 🔮 Number Match · 🗣️ phrase pronunciation · ☝️ Finger Pick double-tap',
 'ja': '🆕 v2.3: 🔮 数字当て · 🗣️ 会話の読み方表示 · ☝️ 指えらび 2回トントン',
 'zh': '🆕 v2.3: 🔮 猜数字 · 🗣️ 会话读音 · ☝️ 手指选人 连点两下',
 'th': '🆕 v2.3: 🔮 ทายตัวเลข · 🗣️ คำอ่านในการ์ดประโยค · ☝️ จิ้มนิ้วเลือกคน แตะสองครั้ง',
 'vi': '🆕 v2.3: 🔮 Đoán số · 🗣️ cách đọc trong thẻ câu nói · ☝️ Chọn ngón tay chạm hai lần',
}
FINGER = {  # 손가락선택 3번째 줄 끝: 탭 → 두 번 톡톡
 'ko': ('화면을 탭하면 다시 해요.', '화면을 두 번 톡톡 누르면 다시 해요.'),
 'en': ('Tap the screen to play again.', 'Double-tap the screen to play again.'),
 'ja': ('画面をタップするともう一度。', '画面を2回トントンでもう一度。'),
 'zh': ('点屏幕再来一次。', '连点两下屏幕再来一次。'),
 'th': ('แตะหน้าจอเพื่อเล่นใหม่', 'แตะหน้าจอสองครั้งเพื่อเล่นใหม่'),
 'vi': ('Chạm màn hình để chơi lại.', 'Chạm hai lần vào màn hình để chơi lại.'),
}
PHRASE = {  # 회화 2번째 줄 뒤에 붙임
 'ko': ' 그 아래 <b>파란 글씨</b>는 내 앱 언어로 적은 발음이에요 (예: สวัสดี → 싸왓디).',
 'en': ' The <b>blue line</b> under it is the pronunciation in your app language (e.g. สวัสดี → sa-wat-di).',
 'ja': ' その下の<b>青い文字</b>はアプリの言語で書いた読み方です（例：안녕하세요 → アンニョンハセヨ）。',
 'zh': ' 下面的<b>蓝色文字</b>是用应用语言写的读音（例：안녕하세요 → annyeonghaseyo）。',
 'th': ' <b>ตัวอักษรสีฟ้า</b>ข้างล่างคือคำอ่านเป็นภาษาของแอป (เช่น 안녕하세요 → อันนยองฮาเซโย)',
 'vi': ' <b>Dòng chữ xanh</b> bên dưới là cách đọc bằng ngôn ngữ của app (vd: สวัสดี → sa-wat-di).',
}
NM = {
 'ko': ['🎲 주사위 → <b>🔮 숫자 맞추기</b>. 이번 판 숫자를 1~6 중에 누르거나 <b>🎲 랜덤으로 정하기</b>. 고른 숫자가 가운데 크게 떠요.',
        '각자 화면에 손가락을 <b>0.5초 꾹</b> 눌렀다 떼면 그 자리에 주사위가 나와요 (여러 명 동시에 돼요).',
        '가운데 숫자가 나온 사람은 빨갛게 <b>당첨! 💀</b> — 벌칙. <b>두 번 톡톡</b>(또는 위 🔄 새 숫자) 누르면 새 숫자로 다음 판.'],
 'en': ['🎲 Dice → <b>🔮 Number Match</b>. Tap a number 1–6 for this round or <b>🎲 Random</b>. The number shows big in the middle.',
        'Everyone <b>press and hold 0.5s</b> on the screen, then let go — a die appears there (several people at once is fine).',
        "Whoever rolls the middle number turns red: <b>You're it! 💀</b> — penalty. <b>Double-tap</b> (or 🔄 New number at the top) for the next round."],
 'ja': ['🎲 サイコロ → <b>🔮 数字当て</b>。今回の数字を1〜6から押すか<b>🎲 ランダムで決める</b>。選んだ数字が真ん中に大きく出ます。',
        'それぞれ画面に指を<b>0.5秒押して</b>離すと、その場所にサイコロが出ます（何人同時でもOK）。',
        '真ん中の数字が出た人は赤く<b>当たり！💀</b> — 罰ゲーム。<b>2回トントン</b>（または上の 🔄 新しい数字）で新しい数字の次の回へ。'],
 'zh': ['🎲 骰子 → <b>🔮 猜数字</b>。从1~6里点一个本局数字，或点<b>🎲 随机决定</b>。选中的数字会在中间大大显示。',
        '每人在屏幕上<b>按住0.5秒</b>再松开，那个位置就会出现骰子（多人同时也可以）。',
        '掷出中间数字的人变红 <b>中招！💀</b> — 受罚。<b>连点两下</b>（或上方 🔄 换数字）换新数字开始下一局。'],
 'th': ['🎲 ลูกเต๋า → <b>🔮 ทายตัวเลข</b> แตะเลข 1–6 ของรอบนี้ หรือ <b>🎲 สุ่มเลข</b> เลขที่เลือกจะขึ้นใหญ่ตรงกลาง',
        'ทุกคน<b>กดนิ้วค้าง 0.5 วิ</b>บนจอแล้วปล่อย จะมีลูกเต๋าขึ้นตรงนั้น (หลายคนพร้อมกันได้)',
        'ใครได้เลขตรงกลางจะเป็นสีแดง <b>โดน! 💀</b> — โดนทำโทษ <b>แตะสองครั้ง</b> (หรือ 🔄 เลขใหม่ ด้านบน) เพื่อเริ่มรอบใหม่ด้วยเลขใหม่'],
 'vi': ['🎲 Xúc xắc → <b>🔮 Đoán số</b>. Chạm một số 1–6 cho ván này hoặc <b>🎲 Chọn ngẫu nhiên</b>. Số đã chọn hiện to ở giữa.',
        'Mỗi người <b>giữ ngón tay 0.5 giây</b> trên màn hình rồi thả — xúc xắc hiện ra ở chỗ đó (nhiều người cùng lúc cũng được).',
        'Ai ra đúng số ở giữa sẽ đỏ lên <b>Dính! 💀</b> — bị phạt. <b>Chạm hai lần</b> (hoặc 🔄 Số mới ở trên) để sang ván mới với số mới.'],
}
keys = list(m.HOW_KEYS); emo = list(m.HOW_EMOJI)
ix = lambda img: [k[0] for k in keys].index(img)
fi, pi = ix('how-finger'), ix('how-phrase')
for L in L6:
    st = m.HOW[L]['steps']
    a, b = FINGER[L]
    if b not in st[fi][2]: assert a in st[fi][2], (L, st[fi][2]); st[fi][2] = st[fi][2].replace(a, b)
    if PHRASE[L].strip() not in st[pi][1]: st[pi][1] = st[pi][1] + PHRASE[L]
    P = m.PAGE[L]
    for k in ['navNew', 'mainP', 'hNew', 'newIntro']: P[k] = P[k].replace('v2.2', 'v2.3')
    P['changes'] = [tx[L] for c in CHANGELOG[:2] for _, tx in c['items']]
    nf = list(P['newFeat'])
    if not nf[1].startswith('🆕 v2.3'): nf.insert(1, NEW[L])
    P['newFeat'] = nf
if not any(k[0] == 'how-nmatch' for k in keys):
    i = ix('how-duel') + 1
    keys.insert(i, ('how-nmatch', 'nmTitle')); emo.insert(i, '🔮')
    for L in L6: m.HOW[L]['steps'].insert(i, NM[L])
m.HOW_KEYS = keys; m.HOW_EMOJI = emo
head = open('tools/manual_text.py', encoding='utf-8').read().split('\nPAGE = {')[0]
pp = lambda o: pprint.pformat(o, width=200, sort_dicts=False)
out = head + '\nPAGE = ' + pp(m.PAGE) + '\n\n# 단계 그림 속 폰 화면 문구\nSHOT = ' + pp(m.SHOT) + '\n\n# 게임 방법: (그림 이름, 제목으로 쓸 앱 문구 키, 설명 3줄)\nHOW_KEYS = ' + repr(m.HOW_KEYS) + '\nHOW_EMOJI = ' + repr(m.HOW_EMOJI) + '\n\nHOW = ' + pp(m.HOW) + '\n'
open('tools/manual_text.py', 'w', encoding='utf-8').write(out)
print('ok', m.PAGE['ko']['hNew'], len(keys))
