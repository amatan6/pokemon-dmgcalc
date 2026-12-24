"""Build data/learnsets.txt (who learns what, and who is in Pokémon Champions) from Pokémon Showdown's public data.

Run: python tools/make_learnsets.py <folder>
<folder> holds the downloaded files (data only, nothing in them is executed):
  champ-learnsets.ts, champ-formats-data.ts   smogon/pokemon-showdown  data/mods/champions/
  learnsets.json, pokedex.json, moves.json    play.pokemonshowdown.com/data/

Also writes data/setup.txt (who can boost its own offence): Japanese name|boosts;boosts...  e.g. atk1 spe1

Output line: Japanese name|C or -|move ids...   C = usable in Pokémon Champions.
Champions species use the Champions learnset, others the newest generation they appear in."""
import json, os, re, sys, importlib, io, contextlib
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = sys.argv[1]
rd = lambda f: open(os.path.join(SRC, f), encoding='utf-8').read()
sys.path.insert(0, H)
with contextlib.redirect_stdout(io.StringIO()):
    B = importlib.import_module('build')          # reuse its verified names / stats / moves

def blocks(txt):
    """Top-level `\tid: { ... \t},` blocks of a Showdown data file."""
    return dict(re.findall(r'^\t(\w+): \{\n(.*?)^\t\},', txt, re.S | re.M))
clearn = {k: set(re.findall(r'^\t\t\t(\w+): \[', v, re.M)) for k, v in blocks(rd('champ-learnsets.ts')).items()}
cfmt = blocks(rd('champ-formats-data.ts'))
champ = {k for k, v in cfmt.items() if 'isNonstandard' not in v and 'Illegal' not in v}
base = json.loads(rd('learnsets.json')); sd = json.loads(rd('pokedex.json'))
tid = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
T = {'Normal':'no','Fire':'fi','Water':'wa','Electric':'el','Grass':'gr','Ice':'ic','Fighting':'fg','Poison':'po','Ground':'gd','Flying':'fl','Psychic':'ps','Bug':'bu','Rock':'ro','Ghost':'gh','Dragon':'dr','Dark':'da','Steel':'st','Fairy':'fa'}
key = lambda n, t, s: (n, t, s)
SK = ['hp', 'atk', 'def', 'spa', 'spd', 'spe']
idx = {}
for i, d in sd.items():
    if d.get('num', 0) > 0:
        idx.setdefault(key(d['num'], ','.join(T.get(t, '?') for t in d['types']), ','.join(str(d['baseStats'][k]) for k in SK)), []).append(i)

num = {}
for l in B.o['dex'].split('\n'):
    p = l.split('|'); num[B.fixname(B.N(p[0]))] = int(p[6])
def chain(i, table):
    """Own set, else the base species' set; plus pre-evolutions."""
    out, seen, any_ = set(), set(), False
    while i and i not in seen:
        seen.add(i); d = sd.get(i, {})
        got = table(i)
        if not got and d.get('baseSpecies'): got = table(tid(d.get('changesFrom') or d['baseSpecies']))
        out |= got or set()
        i = tid(d.get('prevo') or '')
    return out
def newest(i):
    l = base.get(i, {}).get('learnset') or {}
    g = max((int(s[0]) for v in l.values() for s in v), default=0)
    return {m for m, v in l.items() if any(int(s[0]) == g for s in v)}
ids = B.move_ids
# status moves worth a warning: +2 offence, or +1 offence together with speed / bulk
def boosts(i, m):
    fixed = {'bellydrum': {'atk': 6}, 'curse': {'atk': 1, 'def': 1}, 'tidyup': {'atk': 1, 'spe': 1}}  # functions in Showdown's source, not in the JSON
    b = fixed.get(i) or (m.get('boosts') if m['category'] == 'Status' and m['target'] in ('self', 'allies') else None) or {}
    off = max(b.get('atk', 0), b.get('spa', 0))
    ok = off >= 2 or (off == 1 and any(b.get(k, 0) > 0 for k in ('def', 'spd', 'spe')))
    return ' '.join(k + str(b[k]) for k in ('atk', 'spa', 'spe') if b.get(k, 0) > 0) if ok else ''
setup = {i: s for i, m in json.loads(rd('moves.json')).items() if (s := boosts(i, m))}
sets = []
lines, amb, miss, nolearn = [], [], [], []
for n, v in B.dex.items():
    k = num.get(n)
    if k is None:   # forms promoted to species by build.py
        k = num.get(re.sub(r'\(.*', '', n)) or next((x for m, x in num.items() if m.startswith(re.sub(r'\(.*', '', n))), None)
    c = [i for i in idx.get(key(k, v['t'], v['b']), []) if not sd[i].get('forme', '').startswith(('Gmax', 'Totem'))]
    if not c: miss.append(n); continue
    c.sort(key=lambda i: (('メス' in n) != (sd[i].get('forme') == 'F')) + (('(ロー)' in n) != (sd[i].get('forme') == 'Low-Key')))
    if len(c) > 1 and len({frozenset(chain(i, newest)) for i in c}) > 1: amb.append((n, c))
    i = c[0]
    inc = i in champ
    mv = (clearn.get(i) or clearn.get(tid(sd[i].get('changesFrom') or sd[i].get('baseSpecies') or ''))) if inc else chain(i, newest)
    su = sorted({setup[m] for m in mv or [] if m in setup and not (m == 'curse' and 'gh' in v['t'].split(','))})
    if su: sets.append(n + '|' + ';'.join(su))
    mv = sorted(m for m in mv or [] if m in ids)
    if not mv: nolearn.append((n, i))
    lines.append(f"{n}|{'C' if inc else '-'}|{','.join(mv)}")
for l in B.forms:   # battle forms (megas etc.): roster flag only
    b, n, t, s = l.split('|')[:4]
    c = idx.get(key(num.get(b), t, s), [])
    if n not in B.dex: lines.append(f"{n}|{'C' if any(i in champ for i in c) else '-'}|"); (c or miss.append(n))
open(os.path.join(H, 'data', 'learnsets.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
open(os.path.join(H, 'data', 'setup.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sets) + '\n')
print('setup', len(sets), 'kinds', sorted(set(setup.values())))
used = {i for n in B.dex for i in idx.get(key(num.get(n), B.dex[n]['t'], B.dex[n]['b']), [])}
print('written', len(lines), 'champions', sum('|C|' in l for l in lines))
print('no match:', miss); print('ambiguous:', amb); print('no moves:', nolearn)
print('champions species not mapped:', sorted(i for i in champ if i not in used and not re.search(r'(mega[xyz]?|gmax)$', i)))
