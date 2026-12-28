# Lean 4 による検証

[全分野の一覧](../README.md)のうち、当初の14件に対応する定理を [Proofs.lean](Proofs.lean) から読み込む。全件の数学的主張を完全に形式化する作業は継続中。表の右端が未完の範囲である。先行例の有無、実時間、浮動小数点での誤差は別途評価する。

## 再現

Lean 4.35.0 と Python 3.10 以降を使う。Lean の版と依存関係はこのディレクトリに固定した。初回は依存パッケージの取得が必要になる。リポジトリのルートで実行する。

```sh
cd lean
python3 -E -B -S generate.py --prepare
lake exe cache get Mathlib.Algebra.GCDMonoid.IntegrallyClosed Mathlib.FieldTheory.SplittingField.Construction Mathlib.FieldTheory.Finite.Basic Mathlib.LinearAlgebra.Dimension.Constructions Mathlib.LinearAlgebra.Matrix.Rank Mathlib.LinearAlgebra.Vandermonde Mathlib.RingTheory.Polynomial.Basic Mathlib.Tactic.FinCases Mathlib.Tactic.LinearCombination Mathlib.Tactic.FieldSimp Mathlib.Tactic.NormNum Mathlib.Tactic.Ring Mathlib.Tactic.Positivity Mathlib.Tactic.Linarith Mathlib.Tactic.Module
lake build
python3 -E -B -S audit.py
```

`--prepare` はリポジトリにある圧縮証明書から `S100.lrat` を展開し、生成済みの Lean ソースが元データから再生成した内容と一致するかを検査する。2回目以降は `--check` で読み取りだけの検査もできる。入力を更新したら、引数なしで再生成し、差分を読んだ上でビルドと監査を再実行する。依存キャッシュの取得はビルド時間を短くするための手順。

## 何を証明したか

積数は左右の入力に対する線形形式を一つずつ掛け、結果を線形結合するモデルで数える。行列内部の分割は数えない。長さを最高添字で指定する定理では長さが `n+1` になる。

| 記録 | 検証した命題と入口 | 残る範囲 |
|---|---|---|
| FFT | [FFT](Proofs/FFT.lean) で実・複素の各16行の合計、実入力の閉じた式と表の一致、1024点の数値 | 生成回路のDFTとの同一性、閉じた式を導く一般の漸化式 |
| 100入力ソート | [Sort100](Proofs/Sort100.lean) で1,025比較器、28段、反転の充足不能性。[Order](Proofs/Order.lean) の `extend` が計算の存在、`ordered` が全順序の任意の有効な計算での昇順、`conserve` が重複を含む全入力値の保存を証明する | 比較器数・深さの最小性。[追加収録した24回路や削除・交換の下界](../sorting-network/README.md)はPython等で検査 |
| 2×7×13 | [Matrix](Proofs/Matrix.lean) でSLPの全26出力と内積の一致、乗算138、加減算724 | SLPの構文解析・レジスタ抽出器の正しさ |
| 二次代数の平方 | [Algebra](Proofs/Algebra.lean) の `discriminant` と `dyadic`、[Cubes](Proofs/Cubes.lean) で全6,561表の単元条件と分類件数 | 基底変換全体、係数環別のランク下限 |
| 超双対数 | [Optimal](Proofs/Optimal.lean) の `seven` が有理数上の最小積数7を証明。[Seven](Proofs/Seven.lean) と [Centered](Proofs/Centered.lean) は単位倍率、[Algebra](Proofs/Algebra.lean) は任意の非零倍率での成分恒等式、演算数差、正方行列の閾値7 | 演算数モデルの各項を実装から導く証明、有限精度 |
| 3次多項式 | [Cubic](Proofs/Cubic.lean) の全7出力と [Rank](Proofs/Rank.lean) の `sevenLower` | 応用先のテイラー係数への変換全体 |
| 多重複素数 | [Recursive](Proofs/Recursive.lean) の `allLengths` が任意桁の係数再帰を証明。`products` が再帰コストを計算。[Multi3](Proofs/Multi3.lean) 等で1〜3桁の展開も照合 | Python の展開処理が再帰と一致することの一般証明 |
| 一次入力の混合微分 | [Optimal](Proofs/Optimal.lean) の `five` が有理数上の最小積数5を証明。[Affine](Proofs/Affine.lean) で実装由来の全成分も検査 | 浮動小数点での特殊化 |
| 3方向の混合微分 | [Triple](Proofs/Triple.lean) の全8出力で16積の構成を検査。[Substitution](Proofs/Substitution.lean) の `squareZero` を最高添字7に適用すると15積以上 | 15積が可能かの判定 |
| 4タップ | [Windows](Proofs/Windows.lean) と [Rank](Proofs/Rank.lean) の `filterLower` が7積の構成と下限。[Mixed](Proofs/Mixed.lean) は混合微分付き35積の全16出力 | 35積の最小性 |
| 共通平方 | [OutputBound](Proofs/OutputBound.lean) と [Shared](Proofs/Shared.lean) で一般の出力数と下限、Walsh の因数分解に使う和、補間分母の範囲。2変数の[8積](Proofs/Shared8.lean)・[9積](Proofs/Shared9.lean) の全出力 | 一般上界、有限体での階数1方向の分類と次元、分母の必要十分条件 |
| 重み付き畳み込み | [Triangle](Proofs/Triangle.lean) の `criterion` が分離条件を証明。[Interpolation](Proofs/Interpolation.lean) の `necessary` は一般下限、`sufficient` は標数0での分離時の上界、`changeOne` は1係数の変更、`four` は長さ4での8積上界。[Stress](Proofs/Stress.lean) は18件の条件判定 | 分離できない場合の厳密下限。三次方程式の解数は証明済み。残余行列空間との接続、境界ランク、有限体の別検査は未完 |
| 剰余環での観測 | [Observations](Proofs/Observations.lean) の `separate` と `recover` で半整数ずらした2つの法の互いに素性と復元の一意性。`fixed` は標数3で8乗が1となる生成元の多項式が9乗で不変。`obstruction` は次数比較の算術部分 | 観測写像から合同式への変換、有限体の消去多項式、局所から大域への復元、全539行の再現 |
| 整数立方体 | [Algebra](Proofs/Algebra.lean) の `integerCube` は法線が対角形のときの3積、`twoProductScale` は整除補題。[Cubes](Proofs/Cubes.lean) で係数制限を変えた全6,561表の探索と代表例2件 | Smith 標準形への変換、無制限の整数・有理ランクと最小倍率の全分類、符号付き桁表現の一般的な同値証明 |

## 信頼する部分

* [audit.py](audit.py) は読み込んだ全モジュールの名前付き定理・補題に `#print axioms` を実行する。標準の `propext`、`Classical.choice`、`Quot.sound` と明示的に許可した有限計算に限定する。`sorryAx` などが混入すれば失敗する。
* `native_decide` は Lean のコンパイラと実行環境も信頼する。直接使うのは `Cubes.distribution`、`Cubes.dyadicCounts`、`Sort100.size_depth`、`Sort100.valid`、`Sort100.wiring`、`Sort100.noInversion`。`Sort100.conserve` は配線の検査、結論 `Sort100.sorting` は後三つに依存する。LRAT は標準ライブラリの `LRAT.check_sound` を使用する。
* 式を生成する Python は証明の対象外。SLPは元の演算順序に沿って出力ごとの依存部分を取り出す。双線形回路は有理係数の線形形式に直して分母を払う。Lean は各出力を独立の仕様と比較し、積の順序を保つ。分母を払った恒等式から元の出力を得るには、その倍率で割れる係数環が必要になる。
* 整数立方体の集計は8係数を基数64で符号付き整数に詰める。差の各桁は絶対値25以内。最下位桁が64の倍数なら0となる補題は `smallDigit`。集計値は探索した係数範囲内の結果である。
