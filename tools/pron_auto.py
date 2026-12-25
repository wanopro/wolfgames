"""자동으로 만드는 발음 파일 (한 번 실행 → tools/pron/*.txt, 직접 고친 파일은 덮어쓰지 않음: --force 때만)
- en_ko: 한국어 → 로마자 (korean-romanizer)          - en_zh: 중국어 → 병음 (pypinyin + jieba 단어 묶음)
- ja_ko/zh/th/vi: 한글 발음 → 가타카나 (pron_conv)   - th_ko/ja/zh/vi: 한글 발음 → 태국 글자 (pron_conv)
(en_ja, en_th, ja_en, th_en 은 직접 작성)
"""
import sys, os, re, json, subprocess
sys.path.insert(0, 'tools')
from pron_conv import korean_sound, to_katakana, to_thai
D = 'tools/pron'; FORCE = '--force' in sys.argv
ph = json.loads(subprocess.check_output(['node', '-e', "import('./web/i18n.js').then(m=>{const o={};for(const l of ['ko','zh'])o[l]=m.STRINGS[l].phrases.split('|');console.log(JSON.stringify(o))})"]))
def save(name, lines):
    p = os.path.join(D, name)
    if os.path.exists(p) and not FORCE: print('skip', name); return
    assert len(lines) == 95; open(p, 'w', encoding='utf-8').write('\n'.join(lines) + '\n'); print('write', name)
hg = {t: open(f'{D}/{t}.txt', encoding='utf-8').read().rstrip('\n').split('\n') for t in ['th', 'vi', 'en', 'ja', 'zh']}
from korean_romanizer.romanizer import Romanizer
def ko_rom(x):  # 로마자 + 비음화(합니다 → hamnida)
    r = Romanizer(x).romanize().replace('lr', 'll')
    r = re.sub(r'p(?=[nm])', 'm', r); r = re.sub(r'(?<!n)k(?=[nm])', 'ng', r); r = re.sub(r't(?=[nm])', 'n', r)
    return r
save('en_ko.txt', [ko_rom(x) for x in ph['ko']])
import jieba, pypinyin
jieba.setLogLevel(60)
def py(x):
    out = []
    for w in jieba.cut(x):
        if re.search(r'[\u4e00-\u9fff]', w): out.append(''.join(pypinyin.lazy_pinyin(w, style=pypinyin.Style.TONE)))
        else: out.append(w)
    s = ' '.join(out)
    s = re.sub(r' ?([，。！？、…（）~])', lambda m: {'，': ',', '。': '.', '！': '!', '？': '?', '、': ',', '（': ' (', '）': ')'}.get(m.group(1), m.group(1)), s)
    return re.sub(r'\s+', ' ', s).replace('( ', '(').strip()
save('en_zh.txt', [py(x) for x in ph['zh']])
JA = lambda s: s.replace('?', '？').replace('!', '！').replace(', ', '、').replace(',', '、')
save('ja_ko.txt', [JA(to_katakana(korean_sound(x))) for x in ph['ko']])
for t in ['zh', 'th', 'vi']: save(f'ja_{t}.txt', [JA(to_katakana(x, foreign=True)) for x in hg[t]])
save('th_ko.txt', [to_thai(korean_sound(x)) for x in ph['ko']])
for t in ['ja', 'zh', 'vi']: save(f'th_{t}.txt', [to_thai(x) for x in hg[t]])
