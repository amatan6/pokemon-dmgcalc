"""Build dmgcalc.html from template + verified data (Pokémon Showdown data with PokeAPI Japanese names).
Champions-specific move changes are applied on top. Prints a verification report."""
import os, json, unicodedata
H = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(H, 'data')
N = lambda s: unicodedata.normalize('NFKC', s)
def lines(f):
    p = os.path.join(D, f)
    return [l.strip() for l in open(p, encoding='utf-8') if l.strip()] if os.path.exists(p) else []
T = set('no fi wa el gr ic fg po gd fl ps bu ro gh dr da st fa'.split())
o = json.load(open(os.path.join(D, 'pokedata.json'), encoding='utf-8'))

# ---------- moves (+ Champions changes, keyed by Showdown id) ----------
CHAMP = {  # id: (field, value)
    'slash': {'p': 80}, 'bonerush': {'p': 90}, 'crushgrip': {'p': 120}, 'nightdaze': {'p': 90},
    'firstimpression': {'p': 100}, 'spiritshackle': {'p': 90}, 'firelash': {'p': 90}, 'tropkick': {'p': 85},
    'beakblast': {'p': 120}, 'snipeshot': {'p': 85}, 'snaptrap': {'t': 'st'}, 'appleacid': {'p': 90},
    'gravapple': {'p': 90}, 'meteorassault': {'p': 170}, 'psyshieldbash': {'p': 90}, 'mountaingale': {'p': 120},
    'infernalparade': {'p': 65}, 'hardpress': {'p': 100},
    'shadowclaw': {'addf': 'k'}, 'dragonclaw': {'addf': 'k'}, 'crushclaw': {'addf': 'k'}, 'doubleshock': {'addf': 'p'},
    'freezedry': {'rmf': 'e'},
}
moves = {}; champ_applied = []; move_ids = {}  # move_ids: Showdown id -> Japanese name
for l in o['moves'].split('\n'):
    n, t, c, p, f, pr, mid, ns = l.split('|')
    n = N(n); f = '' if f == '-' else f; p = int(p)
    ch = CHAMP.get(mid)
    if ch:
        if 'p' in ch: p = ch['p']
        if 't' in ch: t = ch['t']
        if 'addf' in ch and ch['addf'] not in f: f += ch['addf']
        if 'rmf' in ch: f = f.replace(ch['rmf'], '')
        champ_applied.append(n)
    move_ids[mid] = n
    moves[n] = f"{n}|{t}|{c}|{p}|{f or '-'}|{pr}"

TJ = {'Bug':'むし','Dark':'あく','Dragon':'ドラゴン','Electric':'でんき','Fairy':'フェアリー','Fighting':'かくとう','Fire':'ほのお','Flying':'ひこう','Ghost':'ゴースト','Grass':'くさ','Ground':'じめん','Poison':'どく','Psychic':'エスパー','Rock':'いわ','Steel':'はがね','Water':'みず'}
DEX_FIX = {'ウパー(Paldea)':'ウパー(パルデア)','フラエッテ(Eternal)':'フラエッテ(えいえんのはな)','バケッチャ(Small)':'バケッチャ(ちいさいサイズ)',
  'バケッチャ(Large)':'バケッチャ(おおきいサイズ)','バケッチャ(Super)':'バケッチャ(とくだいサイズ)','パンプジン(Small)':'パンプジン(ちいさいサイズ)',
  'パンプジン(Large)':'パンプジン(おおきいサイズ)','パンプジン(Super)':'パンプジン(とくだいサイズ)','オドリドリ(Pom-Pom)':'オドリドリ(ぱちぱち)'}
DROP = ('バスラオ(Blue-Striped)','バスラオ(White-Striped)','ゲノセクト(Douse)','ゲノセクト(Shock)','ゲノセクト(Burn)','ゲノセクト(Chill)',
  'ビビヨン(Fancy)','ビビヨン(Pokeball)','ザルード(Dada)','イキリンコ(Blue)','イキリンコ(Yellow)')
import re as _re
def fixname(n):
    if n in DEX_FIX: return DEX_FIX[n]
    m = _re.match(r'^(アルセウス|シルヴァディ)\((\w+)\)$', n)
    if m and m.group(2) in TJ: return f'{m.group(1)}({TJ[m.group(2)]})'
    return n
# ---------- forms ----------
FORM_FIX = {'シャリタツ(Curly-Mega)': 'メガシャリタツ', 'シャリタツ(Droopy-Mega)': 'メガシャリタツ(たれたすがた)',
            'シャリタツ(Stretchy-Mega)': 'メガシャリタツ(のびたすがた)', 'ニャオニクス(M-Mega)': 'メガニャオニクス',
            'ニャオニクス(F-Mega)': 'メガニャオニクス(メス)', 'オーガポン(Teal-Tera)': 'オーガポン(みどりのめん・テラスタル)',
            'オーガポン(Wellspring-Tera)': 'オーガポン(いどのめん・テラスタル)', 'オーガポン(Hearthflame-Tera)': 'オーガポン(かまどのめん・テラスタル)',
            'オーガポン(Cornerstone-Tera)': 'オーガポン(いしずえのめん・テラスタル)'}
AB_FIX = {'Special Order': 'とくじょう', 'Embody Aspect (Teal)': 'おもかげやどし', 'Embody Aspect (Wellspring)': 'おもかげやどし',
          'Embody Aspect (Hearthflame)': 'おもかげやどし', 'Embody Aspect (Cornerstone)': 'おもかげやどし'}
forms = []; persist = []
for l in o['forms'].split('\n'):
    b, n, t, s, ab, k, item = l.split('|')
    b, n = fixname(N(b)), N(FORM_FIX.get(n, n)); ab = AB_FIX.get(ab, ab)
    forms.append('|'.join([b, n, t, s, ab, 'メガ' if n.startswith('メガ') else k]))
    if item.startswith('Rusted') or n == 'イルカマン(マイティ)': persist.append((n, t, s, ab))

# ---------- Pokédex ----------
dex = {}
for l in o['dex'].split('\n'):
    p = l.split('|'); n = N(p[0])
    if n in DROP: continue
    n = fixname(n)
    abl = [AB_FIX.get(x, x) for x in p[3:6]]
    dex[n] = {'t': p[1], 'b': p[2], 'ab': ','.join(abl), 'mv': '', 'ns': p[7] if len(p) > 7 else ''}
for n, t, s, ab in persist:
    dex.setdefault(n, {'t': t, 'b': s, 'ab': ab + ',,', 'mv': '', 'ns': ''})
# curated default move sets (kept only when the names exist)
NAME_MAP = {'ウーラオス(いちげき)': 'ウーラオス(いちげき)'}
dropped = []
for l in lines('curated_pokemon.txt'):
    n, t, b, m = l.split('|'); n = N(n)
    if n not in dex: dropped.append(n); continue
    mv = [N(x) for x in m.split(',')]
    ok = [x for x in mv if x in moves]
    dex[n]['mv'] = ','.join(ok)

def bases(b):
    b = N(b)
    return [b] if b in dex else [n for n in dex if n.startswith(b + '(')]
gmax = []
for l in lines('gmax.txt'):
    p = l.split('|')
    if len(p) == 3:
        for b in bases(p[0]): gmax.append('|'.join([b, p[1], p[2]]))
zt, zs = [], []
for l in lines('zmoves.txt'):
    p = l.split('|')
    if p[0] == 'Zタイプ' and len(p) == 3: zt.append(p[1] + '|' + p[2])
    elif p[0] == '専用Z' and len(p) == 6:
        bs = bases(p[4])
        for b in bs: zs.append('|'.join([p[1], p[2], p[3], b, N(p[5])]))

# ---------- verification ----------
errs = []
for n, v in dex.items():
    if not all(t in T for t in v['t'].split(',')): errs.append(('type', n))
    st = v['b'].split(',')
    if len(st) != 6 or not all(x.isdigit() and 1 <= int(x) <= 255 for x in st): errs.append(('stat', n))
for l in forms:
    p = l.split('|')
    if p[0] not in dex: errs.append(('form-base', p[0], p[1]))
for m in moves.values():
    p = m.split('|')
    if p[1] not in T or p[2] not in 'PS' or not p[3].isdigit(): errs.append(('move', p[0]))
for l in gmax:
    if l.split('|')[0] not in dex: errs.append(('gmax', l))
# ---------- learnsets / Champions roster (made by tools/make_learnsets.py) ----------
learn = {l.split('|')[0]: l.split('|')[1:] for l in lines('learnsets.txt')}
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
mvno = {n: B36[i // 36] + B36[i % 36] for i, n in enumerate(moves)}
for n in dex:
    if n not in learn: errs.append(('learnset', n))
lrn = [('C' if learn.get(n, ['-', ''])[0] == 'C' else '-') + ''.join(mvno[move_ids[m]] for m in learn.get(n, ['-', ''])[1].split(',') if m) for n in dex]
# ---------- move traits: recoil, recharge, ... (made by tools/make_movetraits.py) ----------
traits = []
for l in lines('move_traits.txt'):
    i, c = l.split('|')
    if i in move_ids: traits.append(mvno[move_ids[i]] + c)
    else: errs.append(('trait', i))
if not traits: errs.append(('trait', 'data/move_traits.txt is missing'))
setup = dict(l.split('|') for l in lines('setup.txt'))   # who can boost its own offence (made by tools/make_learnsets.py)
for n in setup:
    if n not in dex: errs.append(('setup', n))
if not setup: errs.append(('setup', 'data/setup.txt is missing'))
champf = [n for n, v in learn.items() if n not in dex and v[0] == 'C']
nonjp = [n for n in list(dex) + [f.split('|')[1] for f in forms] if any('a' <= ch.lower() <= 'z' for ch in n) and not _re.search(r'(メガ.*[XYZ]$|ポリゴンZ)', n)]

dexs = '\n'.join(f"{n}|{v['t']}|{v['b']}|{v['ab']}|{v['mv']}" for n, v in dex.items())
tpl = open(os.path.join(H, 'src', 'template.html'), encoding='utf-8').read()
for k, v in {'DEX': dexs, 'MOVES': '\n'.join(moves.values()), 'FORMS': '\n'.join(forms),
             'GMAX': '\n'.join(gmax), 'ZTYPE': '\n'.join(zt), 'ZSIG': '\n'.join(zs), 'LEARN': '\n'.join(lrn), 'CHAMPF': '\n'.join(champf), 'TRAIT': '\n'.join(traits), 'SETUP': '\n'.join(k + '|' + v for k, v in setup.items())}.items():
    assert '`' not in v and '${' not in v
    tpl = tpl.replace('/*@' + k + '@*/', v)
open(os.path.join(H, 'dist', 'dmgcalc.html'), 'w', encoding='utf-8').write(tpl)

# ---------- PWA for phones (docs/ is served by GitHub Pages) ----------
import hashlib, shutil
P = os.path.join(H, 'src', 'pwa'); W = os.path.join(H, 'docs'); os.makedirs(W, exist_ok=True)
page = open(os.path.join(P, 'head.html'), encoding='utf-8').read() + tpl + '\n</body>\n</html>\n'
icons = ['icon-180.png', 'icon-192.png', 'icon-512.png']
hsh = hashlib.sha256(page.encode('utf-8'))
for f in ['manifest.webmanifest'] + icons:
    hsh.update(open(os.path.join(P, f), 'rb').read())
ver = hsh.hexdigest()[:10]
open(os.path.join(W, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
sw = open(os.path.join(P, 'sw.js'), encoding='utf-8').read().replace('__VERSION__', ver)
open(os.path.join(W, 'sw.js'), 'w', encoding='utf-8', newline='\n').write(sw)
for f in ['manifest.webmanifest'] + icons:
    shutil.copyfile(os.path.join(P, f), os.path.join(W, f))
open(os.path.join(W, '.nojekyll'), 'w').close()
print('pwa: docs/ written, cache version', ver)
print('dex', len(dex), 'moves', len(moves), 'forms', len(forms), 'megas', sum(1 for f in forms if f.split('|')[5] == 'メガ'),
      'gmax', len(gmax), 'ztype', len(zt), 'zsig', len(zs))
print('champions roster', sum(l[0] == 'C' for l in lrn), '+ forms', len(champf))
print('move traits', len(traits))
print('champions move changes applied:', len(champ_applied), champ_applied)
print('curated dropped (not in dex):', dropped)
print('validation errors:', errs)
print('names with latin letters:', nonjp)
