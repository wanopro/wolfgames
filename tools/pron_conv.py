"""한글 발음 → 가타카나 / 태국 글자 변환 (회화 발음 표기용)
- 한국어 화면용으로 직접 쓴 한글 발음(tools/pron/<현지어>.txt)을 일본어·태국어 화면용으로 바꿀 때 사용
- 한국어 문장(현지어가 한국어일 때)은 먼저 korean_sound() 로 소리 나는 대로 바꿈 (연음·비음화 정도)
"""
import re

CHO = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ'
JUNG = ['ㅏ', 'ㅐ', 'ㅑ', 'ㅒ', 'ㅓ', 'ㅔ', 'ㅕ', 'ㅖ', 'ㅗ', 'ㅘ', 'ㅙ', 'ㅚ', 'ㅛ', 'ㅜ', 'ㅝ', 'ㅞ', 'ㅟ', 'ㅠ', 'ㅡ', 'ㅢ', 'ㅣ']
JONG = ['', 'ㄱ', 'ㄲ', 'ㄳ', 'ㄴ', 'ㄵ', 'ㄶ', 'ㄷ', 'ㄹ', 'ㄺ', 'ㄻ', 'ㄼ', 'ㄽ', 'ㄾ', 'ㄿ', 'ㅀ', 'ㅁ', 'ㅂ', 'ㅄ', 'ㅅ', 'ㅆ', 'ㅇ', 'ㅈ', 'ㅊ', 'ㅋ', 'ㅌ', 'ㅍ', 'ㅎ']


def dec(ch):
    o = ord(ch) - 0xAC00
    if not 0 <= o < 11172: return None
    return CHO[o // 588], JUNG[(o % 588) // 28], JONG[o % 28]


def com(c, v, f=''):
    return chr(0xAC00 + CHO.index(c) * 588 + JUNG.index(v) * 28 + JONG.index(f))


# 받침 대표음
REP = {'ㄲ': 'ㄱ', 'ㄳ': 'ㄱ', 'ㄺ': 'ㄱ', 'ㅋ': 'ㄱ', 'ㄵ': 'ㄴ', 'ㄶ': 'ㄴ', 'ㅅ': 'ㄷ', 'ㅆ': 'ㄷ', 'ㅈ': 'ㄷ', 'ㅊ': 'ㄷ', 'ㅌ': 'ㄷ', 'ㅎ': 'ㄷ',
       'ㄼ': 'ㄹ', 'ㄽ': 'ㄹ', 'ㄾ': 'ㄹ', 'ㅀ': 'ㄹ', 'ㄻ': 'ㅁ', 'ㅄ': 'ㅂ', 'ㄿ': 'ㅂ', 'ㅍ': 'ㅂ'}
# 연음: 받침 → 다음 초성
LIA = {'ㄱ': 'ㄱ', 'ㄲ': 'ㄲ', 'ㄴ': 'ㄴ', 'ㄷ': 'ㄷ', 'ㄹ': 'ㄹ', 'ㅁ': 'ㅁ', 'ㅂ': 'ㅂ', 'ㅅ': 'ㅅ', 'ㅆ': 'ㅆ', 'ㅈ': 'ㅈ', 'ㅊ': 'ㅊ', 'ㅋ': 'ㅋ', 'ㅌ': 'ㅌ', 'ㅍ': 'ㅍ'}


def korean_sound(text):
    """한국어 문장을 소리 나는 대로 (연음 · ㅎ 탈락 · 비음화 · 된소리 조금)"""
    cs = list(text)
    for i in range(len(cs) - 1):
        a, b = dec(cs[i]), dec(cs[i + 1])
        if not a or not b: continue
        c1, v1, f1 = a; c2, v2, f2 = b
        if f1 == 'ㅎ' and c2 == 'ㅇ': f1 = ''
        elif f1 in ('ㄶ', 'ㅀ') and c2 == 'ㅇ': f1 = 'ㄴ' if f1 == 'ㄶ' else 'ㄹ'
        if c2 == 'ㅇ' and f1 == 'ㅆ':  # 있어요 → 읻써요 (가타카나 イッソヨ)
            c2, f1 = 'ㅆ', 'ㄷ'
        elif c2 == 'ㅇ' and f1 in LIA:  # 연음
            c2, f1 = LIA[f1], ''
        elif c2 == 'ㅇ' and f1 in ('ㄳ', 'ㄺ', 'ㄻ', 'ㄼ', 'ㅄ', 'ㄵ'):
            keep, move = {'ㄳ': ('ㄱ', 'ㅅ'), 'ㄺ': ('ㄹ', 'ㄱ'), 'ㄻ': ('ㄹ', 'ㅁ'), 'ㄼ': ('ㄹ', 'ㅂ'), 'ㅄ': ('ㅂ', 'ㅅ'), 'ㄵ': ('ㄴ', 'ㅈ')}[f1]
            f1, c2 = keep, move
        else:
            r = REP.get(f1, f1)
            if c2 in 'ㄴㅁ' and r in ('ㄱ', 'ㄷ', 'ㅂ'): r = {'ㄱ': 'ㅇ', 'ㄷ': 'ㄴ', 'ㅂ': 'ㅁ'}[r]  # 비음화
            if c2 == 'ㅎ' and r in ('ㄱ', 'ㄷ', 'ㅂ'): c2, r = {'ㄱ': 'ㅋ', 'ㄷ': 'ㅌ', 'ㅂ': 'ㅍ'}[r], ''  # 격음화
            elif r in ('ㄱ', 'ㄷ', 'ㅂ') and c2 in 'ㄱㄷㅂㅅㅈ': c2 = {'ㄱ': 'ㄲ', 'ㄷ': 'ㄸ', 'ㅂ': 'ㅃ', 'ㅅ': 'ㅆ', 'ㅈ': 'ㅉ'}[c2]  # 된소리
            if r == 'ㄴ' and c2 == 'ㄹ': r = 'ㄹ'
            f1 = r
        cs[i] = com(c1, v1, f1); cs[i + 1] = com(c2, v2, f2)
    out = []
    for ch in cs:
        d = dec(ch)
        out.append(com(d[0], d[1], REP.get(d[2], d[2])) if d else ch)
    return ''.join(out)


# ---------------- 가타카나 ----------------
# 자음 → (단어 처음, 가운데) 가타카나 행 (a i u e o)
K_ROW = {
    'k': 'カキクケコ', 'g': 'ガギグゲゴ', 's': 'サシスセソ', 'z': 'ザジズゼゾ', 't': 'タティトゥテト', 'd': 'ダディドゥデド',
    'n': 'ナニヌネノ', 'h': 'ハヒフヘホ', 'b': 'バビブベボ', 'p': 'パピプペポ', 'm': 'マミムメモ', 'r': 'ラリルレロ', '': 'アイウエオ',
    'ch': ['チャ', 'チ', 'チュ', 'チェ', 'チョ'], 'j': ['ジャ', 'ジ', 'ジュ', 'ジェ', 'ジョ'],
}


def _row(c):
    r = K_ROW[c]
    if isinstance(r, list): return r
    if c in ('t', 'd'):  # タ ティ トゥ テ ト
        a, i, u, e, o = (r[0], r[1:3], r[3:5], r[5], r[6])
        return [a, i, u, e, o]
    return list(r)


# 초성 → (처음, 가운데) 자음
K_CHO = {'ㄱ': ('k', 'g'), 'ㄲ': ('k', 'k'), 'ㅋ': ('k', 'k'), 'ㄴ': ('n', 'n'), 'ㄷ': ('t', 'd'), 'ㄸ': ('t', 't'), 'ㅌ': ('t', 't'),
         'ㄹ': ('r', 'r'), 'ㅁ': ('m', 'm'), 'ㅂ': ('p', 'b'), 'ㅃ': ('p', 'p'), 'ㅍ': ('p', 'p'), 'ㅅ': ('s', 's'), 'ㅆ': ('s', 's'),
         'ㅇ': ('', ''), 'ㅈ': ('ch', 'j'), 'ㅉ': ('ch', 'ch'), 'ㅊ': ('ch', 'ch'), 'ㅎ': ('h', 'h')}
# 모음 → (반모음 y/w, 기본 모음 a i u e o)
K_V = {'ㅏ': ('', 'a'), 'ㅐ': ('', 'e'), 'ㅑ': ('y', 'a'), 'ㅒ': ('y', 'e'), 'ㅓ': ('', 'o'), 'ㅔ': ('', 'e'), 'ㅕ': ('y', 'o'), 'ㅖ': ('y', 'e'),
       'ㅗ': ('', 'o'), 'ㅘ': ('w', 'a'), 'ㅙ': ('w', 'e'), 'ㅚ': ('w', 'e'), 'ㅛ': ('y', 'o'), 'ㅜ': ('', 'u'), 'ㅝ': ('w', 'o'),
       'ㅞ': ('w', 'e'), 'ㅟ': ('w', 'i'), 'ㅠ': ('y', 'u'), 'ㅡ': ('', 'u'), 'ㅢ': ('', 'ui'), 'ㅣ': ('', 'i')}
VI = 'aiueo'
SMALL = {'a': 'ァ', 'i': 'ィ', 'u': 'ゥ', 'e': 'ェ', 'o': 'ォ'}
YSMALL = {'a': 'ャ', 'u': 'ュ', 'o': 'ョ', 'e': 'ェ', 'i': 'ィ'}
K_JONG = {'ㄱ': 'ク', 'ㄴ': 'ン', 'ㄷ': 'ッ', 'ㄹ': 'ル', 'ㅁ': 'ム', 'ㅂ': 'プ', 'ㅇ': 'ン', 'ㅅ': 'ッ'}


def _kana(cons, semi, vow):
    if vow == 'ui': return _kana(cons, '', 'u') + 'イ'
    row = _row(cons)
    if semi == 'w':
        if cons == '': return {'a': 'ワ', 'o': 'ウォ', 'e': 'ウェ', 'i': 'ウィ', 'u': 'ウ'}[vow]
        return row[2] + SMALL[vow] if vow != 'u' else row[2]
    if semi == 'y':
        if cons == '': return {'a': 'ヤ', 'u': 'ユ', 'o': 'ヨ', 'e': 'イェ', 'i': 'イ'}[vow]
        if cons in ('ch', 'j'): return row[1][:-0 or None][0] + YSMALL[vow] if vow != 'i' else row[1]
        if vow == 'e': return row[1] + 'ェ'
        return row[1] + YSMALL[vow]
    if vow == 'u' and semi == '' and cons in ('ch', 'j'): return 'ツ' if cons == 'ch' else 'ズ'
    if cons == 's' and vow == 'i': return 'シ'
    if cons == 'z' and vow == 'i': return 'ジ'
    if cons == 'h' and vow == 'u': return 'フ'
    return row[VI.index(vow)]


def to_katakana(text, foreign=False):
    """foreign=True: 외국어를 한글로 적은 발음 → ㄱㄷㅂㅈ 은 늘 탁음(ガ ダ バ ジャ), False: 한국어 → 단어 처음은 청음"""
    out = []; prev_syll = False
    for ch in text:
        d = dec(ch)
        if not d:
            out.append({' ': '・' if False else ' ', '-': 'ー'}.get(ch, ch)); prev_syll = False; continue
        c, v, f = d
        cons = K_CHO[c][1 if (prev_syll or foreign) else 0]
        semi, vow = K_V[v]
        k = _kana(cons, semi, vow)
        if f: k += K_JONG.get(REP.get(f, f), '')
        out.append(k); prev_syll = True
    s = ''.join(out)
    s = s.replace('-', 'ー')
    return s


# ---------------- 태국 글자 ----------------
T_CHO = {'ㄱ': 'ก', 'ㄲ': 'ก', 'ㅋ': 'ค', 'ㄴ': 'น', 'ㄷ': 'ด', 'ㄸ': 'ต', 'ㅌ': 'ท', 'ㄹ': 'ร', 'ㅁ': 'ม', 'ㅂ': 'บ', 'ㅃ': 'ป', 'ㅍ': 'พ',
         'ㅅ': 'ซ', 'ㅆ': 'ส', 'ㅇ': 'อ', 'ㅈ': 'จ', 'ㅉ': 'จ', 'ㅊ': 'ช', 'ㅎ': 'ฮ'}
T_JONG = {'ㄱ': 'ก', 'ㄴ': 'น', 'ㄷ': 'ด', 'ㄹ': 'ล', 'ㅁ': 'ม', 'ㅂ': 'บ', 'ㅇ': 'ง', 'ㅅ': 'ด'}


def _thai_syll(C, v, F):
    """C = 태국 초성 글자(들), v = 한글 모음, F = 태국 받침 글자 ('' = 열린 음절)"""
    open_ = F == ''
    if v == 'ㅏ': return C + ('า' if open_ else 'ั' + F) if F not in ('ง',) or True else ''
    if v in ('ㅐ',): return 'แ' + C + ('' if open_ else '็' + F) if not open_ else 'แ' + C
    if v in ('ㅔ',): return 'เ' + C + ('' if open_ else '็' + F) if not open_ else 'เ' + C
    if v == 'ㅑ': return C + 'ย' + ('า' if open_ else 'ั' + F)
    if v in ('ㅒ', 'ㅖ'): return ('เ' + C if open_ else 'เ' + C + '็' + F)  # 계 → เค
    if v == 'ㅓ': return C + 'อ' + F
    if v == 'ㅕ': return C + 'ยอ' + F  # 녕 → นยอง
    if v == 'ㅗ': return 'โ' + C + F
    if v == 'ㅛ': return 'เ' + C + 'ียว'  # 쿄 → เคียว
    if v == 'ㅜ': return C + ('ู' if open_ else 'ุ' + F)
    if v == 'ㅠ': return C + 'ิว' if open_ else C + 'ิว' + F
    if v == 'ㅡ': return C + ('ือ' if open_ else 'ึ' + F)
    if v == 'ㅢ': return C + 'ือี' + F
    if v == 'ㅣ': return C + ('ี' if open_ else 'ิ' + F)
    if v == 'ㅘ': return C + 'ว' + ('า' if open_ else 'ั' + F)
    if v == 'ㅝ': return C + 'วอ' + F
    if v in ('ㅙ', 'ㅚ', 'ㅞ'): return 'เ' + C + 'ว' + F
    if v == 'ㅟ': return C + 'วี' + F
    return C


def to_thai(text):
    out = []; cs = list(text); i = 0
    while i < len(cs):
        ch = cs[i]; i += 1
        d = dec(ch)
        if not d: out.append(ch); continue
        c, v, f = d
        # 이중모음 묶기: 아이 → ไ, 아오/아우 → เ-า, 오이 → โ-ย, 우이 → -ุย, 어이 → -อย
        nx = dec(cs[i]) if i < len(cs) else None
        if not f and nx and nx[0] == 'ㅇ' and not nx[2] and c != 'ㅇ' or (not f and nx and nx[0] == 'ㅇ' and not nx[2] and c == 'ㅇ' and v in ('ㅏ', 'ㅗ')):
            C = T_CHO[c]; pair = (v, nx[1]); done = True
            if pair == ('ㅏ', 'ㅣ'): out.append('ไ' + C)
            elif pair in (('ㅏ', 'ㅗ'), ('ㅏ', 'ㅜ')): out.append('เ' + C + 'า')
            elif pair == ('ㅗ', 'ㅣ'): out.append('โ' + C + 'ย')
            elif pair == ('ㅜ', 'ㅣ'): out.append(C + 'ุย')
            elif pair == ('ㅓ', 'ㅣ'): out.append(C + 'อย')
            else: done = False
            if done: i += 1; continue
        F = T_JONG.get(REP.get(f, f), '') if f else ''
        if c == 'ㅇ' and v in ('ㅘ', 'ㅝ', 'ㅙ', 'ㅚ', 'ㅞ', 'ㅟ'):  # 와·워·웨·위 → ว 로 시작
            v2 = {'ㅘ': 'ㅏ', 'ㅝ': 'ㅓ', 'ㅙ': 'ㅔ', 'ㅚ': 'ㅔ', 'ㅞ': 'ㅔ', 'ㅟ': 'ㅣ'}[v]; out.append(_thai_syll('ว', v2, F)); continue
        if c == 'ㅇ' and v in ('ㅑ', 'ㅕ', 'ㅛ', 'ㅠ', 'ㅒ', 'ㅖ'):  # 야·여·요·유·예 → ย 로 시작
            v2 = {'ㅑ': 'ㅏ', 'ㅕ': 'ㅓ', 'ㅛ': 'ㅗ', 'ㅠ': 'ㅜ', 'ㅒ': 'ㅔ', 'ㅖ': 'ㅔ'}[v]; out.append(_thai_syll('ย', v2, F)); continue
        out.append(_thai_syll(T_CHO[c], v, F))
    return ''.join(out).replace('-', '')


if __name__ == '__main__':
    for t in ['싸왓디', '깜 언', '씨에시에', '감사합니다', '화장실 어디예요?', '웨어 이즈 더 레스트룸?', '또이 콤 히에우', '코-리 나시데', '쪼 또이 쌤 특 던']:
        print(t, '|', to_katakana(korean_sound(t) if t in ('감사합니다', '화장실 어디예요?') else t), '|', to_thai(korean_sound(t) if t in ('감사합니다', '화장실 어디예요?') else t))
