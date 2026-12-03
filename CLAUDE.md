# CLAUDE.md

ポケモン対戦用のダメージ計算ツール。利用者は対戦中にスマホやPCで素早く結果を見たい。日本語UI。

## 作業ルール

- 編集するのは `src/template.html`・`build.py`・`data/`。`dist/dmgcalc.html` は直接編集しない
- 変更したら `python3 build.py` を実行し、`validation errors: []` と `names with latin letters: []` を確認する
- 仕様はポケモンチャンピオンズ基準。チャンピオンズにないものは直近の世代に合わせる
- データ（種族値・タイプ・特性・技）を記憶から書かない。必ず公開データ（Showdown / PokeAPI）で裏を取る。過去に記憶ベースのデータで多数の誤りが出た
- 1ファイル完結を保つ（外部スクリプトは許可されたCDNのみ、データはHTMLに埋め込み）
- スマホ幅（400px前後）で横スクロールが出ないこと

## スマホアプリ（PWA）

- `build.py` が `docs/` にスマホ用の PWA を出力する（`src/pwa/head.html` ＋ ビルド結果 ＋ `manifest.webmanifest`・`sw.js`・アイコン）。GitHub Pages で `main` ブランチの `/docs` を公開する想定
- `sw.js` のキャッシュ名はビルドごとにハッシュで変わる。ページはネット優先、それ以外はキャッシュ優先（初回表示後はオフラインでも動く）
- アイコンは `python tools/make_icons.py` で `src/pwa/icon-*.png` を作り直す（外部ライブラリ不要）
- `docs/` も `dist/` と同じく直接編集しない

## コードの要点（src/template.html）

- データ: `DEX`（名前→タイプ/種族値/特性/初期技）、`MV`（技）、`FORMS`（ベース名→メガシンカ等の戦闘中フォルム）、`GMAX`、`ZT`/`ZSIG`
- 状態: `S`（`me`/`op` の手持ち6枠、`sel` が先発、`F` がフィールド）。`localStorage` の `dmgcalc-v1` に保存
- ポケモンの状態: `form`（メガ等）、`sp`（能力ポイント）、`rk`（攻防特攻特防素早のランク）、`item`、`tera`/`teraT`、`pw`（dyn/gmax/z）、`st`（brn/par）、`on`（特性発動）、`hp`（%）
- 計算: `view()` でフォルム適用 → `stat()` 実数値 → `moveInfo()` で技の変換（ダイマックス/Z/スキン系） → `calc()` ダメージ16通り → `koText()` 確定数
- `speedOf()` 素早さ（スカーフ・おいかぜ・まひ・ランク・天候特性）。`firstSide()` で先攻判定し、ダメージ枠の並び順に使う
- 描画: `update()` が全体を再描画。素早さ枠 `renderSpeed()`、ダメージ枠 `renderRes()` にチェック項目（`data-ck`）とクリア（`data-act="clr"`）がある
- 検索: `kn()` でひらがな/カタカナ/濁点/小書き/長音を正規化する `fuzzy()`

## 未対応・今後の候補

- 技の習得可否の判定（全ポケモンが全技を選べる）
- 先制技の優先度をダメージ枠の並び順に反映していない
- 一部のメガの新特性（かんつうドリル、ふかしのこぶしの貫通など）は計算に未反映
- テラスタル・ダイマックス・Zわざがチャンピオンズで使えるかは未確認
