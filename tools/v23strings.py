# v2.3 새 문구 (ko, en, ja, zh, th, vi) — 🔮 숫자 맞추기 · 손가락선택 두 번 톡톡 · 회화 발음
# 사용: python3 tools/v23strings.py → python3 tools/gen_web_i18n.py → python3 tools/gen_dual.py
S = {
 'nmTitle': ['숫자 맞추기', 'Number Match', '数字当て', '猜数字', 'ทายตัวเลข', 'Đoán số'],
 'nmSub': ['정한 숫자가 나오면 당첨!', 'Roll the chosen number = you\'re it!', '決めた数字が出たら当たり！', '掷出选定的数字就中招！', 'ทอยได้เลขที่เลือก = โดน!', 'Ra đúng số đã chọn là dính!'],
 'nmPick': ['이번 판 숫자를 골라요', "Pick this round's number", '今回の数字を選んでね', '选这一局的数字', 'เลือกเลขของรอบนี้', 'Chọn số cho ván này'],
 'nmRandom': ['🎲 랜덤으로 정하기', '🎲 Random', '🎲 ランダムで決める', '🎲 随机决定', '🎲 สุ่มเลข', '🎲 Chọn ngẫu nhiên'],
 'nmHint': ['각자 손가락을 0.5초 꾹 누르면 주사위가 나와요\n가운데 숫자가 나오면 당첨!', 'Everyone press and hold 0.5s to roll a die\nRoll the number in the middle = you\'re it!', 'それぞれ指を0.5秒押すとサイコロが出ます\n真ん中の数字が出たら当たり！', '每人手指按住0.5秒就会掷出骰子\n掷出中间的数字就中招！', 'ทุกคนกดนิ้วค้าง 0.5 วิ เพื่อทอยลูกเต๋า\nได้เลขตรงกลาง = โดน!', 'Mỗi người giữ ngón tay 0.5 giây để gieo xúc xắc\nRa đúng số ở giữa là dính!'],
 'nmAgain': ['두 번 톡톡 → 새 숫자로 다음 판', 'Double-tap → next round with a new number', 'トントンと2回 → 新しい数字で次へ', '连点两下 → 换新数字下一局', 'แตะสองครั้ง → รอบใหม่ เลขใหม่', 'Chạm hai lần → ván mới, số mới'],
 'nmNew': ['🔄 새 숫자', '🔄 New number', '🔄 新しい数字', '🔄 换数字', '🔄 เลขใหม่', '🔄 Số mới'],
 'nmCont': ['당첨자 없음 — 두 번 톡톡 → 같은 숫자로 이어서', 'No one yet — double-tap → keep going with the same number', 'まだ誰も当たってない — 2回トントン → 同じ数字で続ける', '还没人中招 — 连点两下 → 用同一个数字继续', 'ยังไม่มีใครโดน — แตะสองครั้ง → เล่นต่อด้วยเลขเดิม', 'Chưa ai dính — chạm hai lần → tiếp tục với số cũ'],
 'nmHit': ['당첨! 💀', "You're it! 💀", '当たり！💀', '中招！💀', 'โดน! 💀', 'Dính! 💀'],
}
MENU = {'menuDiceSub': ('end', ['숫자 맞추기', 'Number Match', '数字当て', '猜数字', 'ทายตัวเลข', 'Đoán số'])}
MENU2 = None
# 이미 있는 문구 바꾸기
REPLACE = {
 'fingerAgain': ['두 번 톡톡 누르면 다시 해요', 'Double-tap the screen to play again', '画面を2回トントンでもう一度', '连点两下屏幕再来一次', 'แตะหน้าจอสองครั้งเพื่อเล่นอีกรอบ', 'Chạm hai lần vào màn hình để chơi lại'],
}
if __name__ == '__main__':
    import json, re
    P = 'app/src/main/java/com/wolfgames/app/i18n/Strings.kt'
    src = open(P, encoding='utf-8').read()
    LANGS = ['Ko', 'En', 'Ja', 'Zh', 'Th', 'Vi']
    kq = lambda v: json.dumps(v, ensure_ascii=False).replace('$', '\\$')
    for k, v in S.items():
        assert len(v[2] if isinstance(v, tuple) else v) == 6, k
    decl = ''.join(f'    lateinit var {k}: {v[1] if isinstance(v, tuple) else "String"}\n' for k, v in S.items() if f'lateinit var {k}:' not in src)
    i = src.index('\n}\n', src.index('class Strings {')); src = src[:i + 1] + decl + src[i + 1:]
    for li, L in enumerate(LANGS):
        head = f'val {L}Strings = Strings().apply {{'
        st = src.index(head); en = src.index('\n}\n', st); body = src[st:en]; add = ''
        for k, v in S.items():
            if re.search(rf'^    {k} = ', body, re.M): continue
            add += f'    {k} = {v[2][li] if isinstance(v, tuple) else kq(v[li])}\n'
        for k, (where, names) in MENU.items():
            m = re.search(rf'^    {k} = "(.*)"$', body, re.M); assert m, k
            items = m.group(1).split(' · ')
            if names[li] not in items:
                if where == 'beforeLast': items.insert(len(items) - 1, names[li])
                else: items.append(names[li])
            body = body[:m.start()] + f'    {k} = "' + ' · '.join(items) + '"' + body[m.end():]
        src = src[:st] + body + ('\n' + add.rstrip('\n') if add else '') + src[en:]
    for k, vals in REPLACE.items():
        for li, L in enumerate(LANGS):
            head = f'val {L}Strings = Strings().apply {{'
            st = src.index(head); en = src.index('\n}\n', st); body = src[st:en]
            m = re.search(rf'^    {k} = .*$', body, re.M); assert m, k
            body = body[:m.start()] + f'    {k} = {kq(vals[li])}' + body[m.end():]
            src = src[:st] + body + src[en:]
    open(P, 'w', encoding='utf-8').write(src); print('ok', len(S))
    if MENU2:
        MENU = MENU2; MENU2 = None; S = {}
        src = open(P, encoding='utf-8').read()
        for li, L in enumerate(LANGS):
            head = f'val {L}Strings = Strings().apply {{'
            st = src.index(head); en = src.index('\n}\n', st); body = src[st:en]
            for k, (where, names) in MENU.items():
                m = re.search(rf'^    {k} = "(.*)"$', body, re.M); items = m.group(1).split(' · ')
                if names[li] not in items: items.append(names[li])
                body = body[:m.start()] + f'    {k} = "' + ' · '.join(items) + '"' + body[m.end():]
            src = src[:st] + body + src[en:]
        open(P, 'w', encoding='utf-8').write(src)
