# v2.2 새 문구 (ko, en, ja, zh, th, vi) — 💰 중간 정산 금액 직접 입력
# 사용: python3 tools/v22strings.py → python3 tools/gen_web_i18n.py → python3 tools/gen_dual.py
S = {
 'stMidEdit': ['✏️ 금액을 누르면 실제로 주고받은 만큼 바꿀 수 있어요 (0이면 빼요). 모자라거나 더 준 차이는 다음 정산으로 넘어가요.',
               '✏️ Tap an amount to change it to what was actually paid (0 = skip). Any shortfall or overpayment carries over to the next settle-up.',
               '✏️ 金額をタップすると実際にやり取りした額に変えられます（0なら除外）。足りない分・多く払った分は次の精算に回ります。',
               '✏️ 点金额可以改成实际收付的数目（0 就跳过）。少给或多给的差额会转到下次结算。',
               '✏️ แตะยอดเงินเพื่อแก้เป็นจำนวนที่จ่ายจริง (0 = ข้าม) ส่วนที่ขาดหรือจ่ายเกินจะยกไปรอบถัดไป',
               '✏️ Chạm vào số tiền để sửa theo số thực tế đã trả (0 = bỏ qua). Phần thiếu hoặc trả dư sẽ chuyển sang lần quyết toán sau.'],
}
MENU = {}
MENU2 = None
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
