"""Build data/move_traits.txt (what a move costs its user) from Pokémon Showdown's public data. Used by the 手持ち tab.

Run: python tools/make_movetraits.py <folder>
<folder> holds (data only, nothing in them is executed):
  moves.json       play.pokemonshowdown.com/data/
  champ-moves.ts   smogon/pokemon-showdown  data/mods/champions/moves.ts

Output line: move id|codes,...   (moves without a trait are left out)
  R recharge turn   C charge turn   2 not twice in a row   O once per battle   1 first turn only   F flinches
  X not usable when simply trading blows   L accuracy 50 or less
  r<n> recoil % of damage   d<n> drain % of damage   h<n> costs n% of max HP
  b<atk:def:spa:spd:spe> own stat changes after hitting   c<...> own stat changes on the charge turn"""
import json, os, re, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SRC = sys.argv[1]
rd = lambda p: open(p, encoding='utf-8').read()
sd = json.loads(rd(os.path.join(SRC, 'moves.json')))
champ = dict(re.findall(r'^\t(\w+): \{\n(.*?)^\t\},', rd(os.path.join(SRC, 'champ-moves.ts')), re.S | re.M))
ids = [l.split('|')[6] for l in json.loads(rd(os.path.join(H, 'data', 'pokedata.json')))['moves'].split('\n')]
SK = ['atk', 'def', 'spa', 'spd', 'spe']
# Conditions that the JSON does not carry (they are functions in Showdown's source).
FIRST = {'fakeout', 'firstimpression'}
ONCE = {'burnup', 'doubleshock'}
NEVER = {'focuspunch', 'shelltrap', 'upperhand', 'dreameater', 'snore', 'lastresort', 'belch', 'steelroller', 'struggle',
         'synchronoise', 'spitup', 'naturalgift', 'fling'}
CHARGE_UP = {'meteorbeam': {'spa': 1}, 'electroshot': {'spa': 1}}
vec = lambda b: ':'.join(str(b.get(k, 0)) for k in SK)
out = []
for i in ids:
    m = sd[i]; f = m.get('flags', {}); c = []
    if f.get('recharge'): c.append('R')
    if f.get('charge'): c.append('C')
    if f.get('cantusetwice'): c.append('2')
    if i in ONCE: c.append('O')
    if i in FIRST: c.append('1')
    if i in NEVER or f.get('futuremove') or m.get('selfdestruct'): c.append('X')
    if m['accuracy'] is not True and m['accuracy'] <= 50: c.append('L')
    if m.get('recoil'): c.append('r%d' % round(100 * m['recoil'][0] / m['recoil'][1]))
    if m.get('drain'): c.append('d%d' % round(100 * m['drain'][0] / m['drain'][1]))
    if m.get('mindBlownRecoil') or m.get('chloroblastRecoil'): c.append('h50')
    s = m.get('secondary') or {}
    if s.get('chance') == 100 and s.get('volatileStatus') == 'flinch': c.append('F')
    b = dict((m.get('self') or {}).get('boosts') or (m.get('selfBoost') or {}).get('boosts') or {})
    if s.get('chance') == 100: b.update((s.get('self') or {}).get('boosts') or {})
    o = re.search(r'^\t\tself: \{\s*boosts: \{(.*?)\}', champ.get(i, ''), re.S | re.M)
    if o: b = {k: int(v) for k, v in re.findall(r'(\w+): (-?\d+)', o.group(1))}
    if b: c.append('b' + vec(b))
    if i in CHARGE_UP: c.append('c' + vec(CHARGE_UP[i]))
    if c: out.append(i + '|' + ','.join(c))
open(os.path.join(H, 'data', 'move_traits.txt'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
print('written', len(out), 'of', len(ids))
