# ダメ計クイック

ポケモンチャンピオンズ基準のダメージ計算ツール。対戦中に先発同士の対面を想定して、メガシンカ・持ち物・ランクなどをチェックで切り替えると、素早さとダメージがすぐ再計算される。

## 使い方

`dist/dmgcalc.html` をブラウザで開くだけで動く（外部サーバー不要、1ファイル完結）。

## ビルド

```sh
python3 build.py
```

`src/template.html` に `data/` のデータを埋め込んで `dist/dmgcalc.html` を生成する。実行時に検証結果（件数、タイプ・種族値の不正、英語のまま残った名前）が表示される。`validation errors: []` になっていることを確認すること。

## 構成

| パス | 内容 |
|---|---|
| `src/template.html` | 画面・計算エンジン（HTML/CSS/JS）。データは `/*@DEX@*/` などのプレースホルダに埋め込まれる |
| `build.py` | データの変換・検証・チャンピオンズの技調整・HTMLへの埋め込み |
| `data/pokedata.json` | ポケモン・フォルム（メガシンカ等）・技。Pokémon Showdown の公開データに PokeAPI の日本語名を付けたもの |
| `data/learnsets.txt` | 覚える技とチャンピオンズ出場の一覧（`tools/make_learnsets.py` で Pokémon Showdown の公開データから生成） |
| `data/move_traits.txt` | 反動・溜め・反動休みなど技の癖（`tools/make_movetraits.py` で Pokémon Showdown の公開データから生成。手持ちタブで使用） |
| `data/setup.txt` | 攻撃・特攻を上げる積み技を覚えるポケモンの一覧（`tools/make_learnsets.py` で生成。注意表示に使用） |
| `data/gmax.txt` | キョダイマックス技（ベース名\|技名\|タイプ） |
| `data/zmoves.txt` | Zわざ（タイプ別と専用） |
| `data/curated_pokemon.txt` | 主要ポケモンの初期技構成 |
| `dist/dmgcalc.html` | ビルド結果 |

## 計算仕様

- 基準はポケモンチャンピオンズ: Lv50、個体値31固定、能力ポイント（合計66・1能力32まで・1ポイントで実数値+1、内部的には努力値 `8p-4` に換算）
- 技の威力変更（チャンピオンズ）は `build.py` の `CHAMP` で適用
- ダメージ式は第9世代（乱数16通り、各補正ごとに切り捨て）
- チャンピオンズにない要素（テラスタル・ダイマックス・Zわざ）は直近の世代の仕様

## データの出典

- [Pokémon Showdown](https://play.pokemonshowdown.com/data/pokedex.json)（種族値・タイプ・特性・技・メガシンカ）
- [PokeAPI](https://github.com/PokeAPI/pokeapi)（日本語名）
- チャンピオンズの変更点: [Serebii](https://serebii.net/pokemonchampions/updatedattacks.shtml)、[GameWith](https://gamewith.jp/pokemon-champions/546461)
