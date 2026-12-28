# Lean 4 による検証

[全分野の一覧](../README.md) · [定理を読み込むファイル](Proofs.lean) · [公理の監査](audit.py)

**537件の名前付き定理・補題を検査し、505件は標準公理のみ、32件はネイティブ実行の結果にも依存する。** 一つの研究結果に複数の補題が必要になるため、件数は独立した成果の数を表さない。

| 特に調べたい問い | 定理と範囲 |
|---|---|
| 全順序の入力で整列し、重複を含む値が保存されるか | [共通定理 `certified`](Proofs/Order.lean)。[35入力](Proofs/Sort35.lean)、[36入力](Proofs/Sort36.lean)、[49入力](Proofs/Sort49.lean)、[100入力28段](Proofs/Sort100.lean)、[100入力26段](Proofs/Sort100D26.lean)の `sorting` に適用 |
| 4変数の平方零代数の乗算に必要な積数は | [W4Review.grouped_four_lower](Proofs/GroupedFour.lean) が任意の体上で36積以上と証明。各変数を左右の入力と出力の補集合のいずれか一つに割り当て、各軸の16座標には任意の線形形式を許す。 [3ケースの分類](Proofs/GroupedFour/Classify.lean) |
| 置換の合成で9積は最小か | [Relabel.minimum](Proofs/Relabel.lean) が有理数上で8積を排除し、9積の構成を検算 |
| 1点を除いたXORで積が減るか | [Puncture.minimum](Proofs/Puncture.lean) が2ビット以上で非零の1点を除くとき、全成分と同数の積が必要と証明 |
| 微分の次数を上げたときにも最小値が分かるか | [JetsAny.minimum](Proofs/JetsAny.lean) で低次部分の次数の和が出力次数になる場合を証明。[FullLine.cubic](Proofs/FullLine.lean) で条件外の反例も証明 |
| 方向数も混合入力の位置も自由に変えたときの最小積数は | [JetUpper.minimum](Proofs/JetUpper.lean) が標数2以外で任意の正の方向数と左右の任意の入力集合について証明 |
| 8積の計算で分母に2と3が必須か | [SmallFields.denominators](Proofs/SmallFields.lean) が2変数で必要性と十分性を証明 |
| 共通倍率6で8積を実現できるか | [Scale.exactScale](Proofs/Scale.lean) が12の倍数だけと証明。[Patch.minimum](Proofs/Patch.lean) は二つの隅をまとめた畳み込みの最小積数を決定 |
| 印の種類を小さい整数で判別できるか | [TypedMatch.recover と noSmall](Proofs/TypedMatch.lean) が任意長での13状態の復元と、昇順の正整数3種で最大6以下の衝突を証明 |
| 同じ環で何回観測しても区別できないか | [Observations.noDecoder](Proofs/Observations.lean) が標数3の例で9次係数の復元を排除 |
| 微分付きフィルタに何積必要か | [21積以上](Proofs/MixedBound.lean)と[35積で足りること](Proofs/Mixed.lean)を検証 |
| 8点Walshの出力を一部保留できるか | [Walsh.correct と reuse](Proofs/Walsh.lean) が3段の和差演算との一致を証明 |

先行例の有無、実行時間、浮動小数点の誤差は別途評価する。

## 再現

Lean 4.35.0 と Python 3.10 以降を使う。Lean の版と依存関係はこのディレクトリに固定した。初回は依存パッケージの取得が必要になる。リポジトリのルートで実行する。

```sh
cd lean
python3 -E -B -S generate.py --prepare
lake exe cache get Mathlib.Algebra.GCDMonoid.IntegrallyClosed Mathlib.FieldTheory.SplittingField.Construction Mathlib.FieldTheory.Finite.Basic Mathlib.LinearAlgebra.Dimension.Constructions Mathlib.LinearAlgebra.Matrix.Rank Mathlib.LinearAlgebra.Vandermonde Mathlib.RingTheory.Polynomial.Basic Mathlib.Tactic.FinCases Mathlib.Tactic.LinearCombination Mathlib.Tactic.FieldSimp Mathlib.Tactic.NormNum Mathlib.Tactic.Ring Mathlib.Tactic.Positivity Mathlib.Tactic.Linarith Mathlib.Tactic.Module
lake build
python3 -E -B -S audit.py
```

`--prepare` はリポジトリにある圧縮証明書から 5件の `Sort*.lrat` を展開し、生成済みの Lean ソースが元データから再生成した内容と一致するかを検査する。2回目以降は `--check` で読み取りだけの検査もできる。入力を更新したら、引数なしで再生成し、差分を読んだ上でビルドと監査を再実行する。依存キャッシュの取得はビルド時間を短くするための手順。

[281問のデータ](../bilinear-complexity/slice-bases/tables.jsonl)と [SliceData](Proofs/SliceData.lean)・[SliceExtra](Proofs/SliceExtra.lean) の一致も上記の生成検査に含む。大きな整数表は `decide +kernel` で検査するため、初回のビルドには数分かかることがある。

## 何を証明したか

積数は左右の入力に対する線形形式を一つずつ掛け、結果を線形結合するモデルで数える。行列内部の分割は数えない。長さを最高添字で指定する定理では長さが `n+1` になる。

| 記録 | 検証した命題と入口 | 残る範囲 |
|---|---|---|
| FFT | [FFT](Proofs/FFT.lean) で実・複素の各16行の合計、[Walsh](Proofs/Walsh.lean) で8点の局所変換、実入力の閉じた式と表の一致、1024点の数値 | 生成回路のDFTとの同一性、閉じた式を導く一般の漸化式 |
| 整列5回路 | 各回路の `size_depth` が個数・段数、`valid` が入出力番号、`wiring` が配線、`noInversion` が逆転の不可能性を検査。[Order](Proofs/Order.lean) で計算の存在・昇順・値の保存を導く | [大規模20回路](../sorting-network/large/README.md)の合成、削除・固定末尾・平均交換回数の下限 |
| [行列積74形状](../matrix-multiplication/catalogue/README.md)のうち2×7×13 | [Matrix](Proofs/Matrix.lean) でSLPの全26出力と内積の一致、乗算138、加減算724 | 残る73形状のLean化、SLPの構文解析・レジスタ抽出器の正しさ |
| [基底変換の89問](../bilinear-complexity/slice-bases/README.md) | [Slice](Proofs/Slice.lean) と [SliceData](Proofs/SliceData.lean)・[SliceExtra](Proofs/SliceExtra.lean) が89式と28件の最小性、6つの整数構成を検証 | 元の回路からの抽出、基底探索の過程、比較成績、残りの式の最小性 |
| [置換の合成](../bilinear-complexity/slice-bases/permutations.md) | [ThreeTerms](Proofs/ThreeTerms.lean)、[BlockBound](Proofs/BlockBound.lean)、[Relabel](Proofs/Relabel.lean) で8積の排除と9積の構成 | 探索での発見過程、倍率6の必要性 |
| [XORの1点除外](../convolution/punctured-xor/README.md) | [Hole](Proofs/Hole.lean) の一般下限と7成分の最小性、[Puncture](Proofs/Puncture.lean) による任意次元の証明 | 一般の部分集合族での区間式、整数上の最小性 |
| [反周期の3点](../convolution/wrap-three/README.md) | [Wrap](Proofs/Wrap.lean) の `minimum` が非零整数倍率の全場合を証明 | 他の長さへの拡張 |
| 二次代数の平方 | [Algebra](Proofs/Algebra.lean) の `discriminant` と `dyadic`、[Cubes](Proofs/Cubes.lean) で全6,561表の単元条件と分類件数 | 基底変換全体、係数環別のランク下限 |
| 超双対数 | [Optimal](Proofs/Optimal.lean) の `seven` が有理数上の最小積数7を証明。[Seven](Proofs/Seven.lean) と [Centered](Proofs/Centered.lean) は単位倍率、[Algebra](Proofs/Algebra.lean) は任意の非零倍率での成分恒等式、演算数差、正方行列の閾値7 | 演算数モデルの各項を実装から導く証明、有限精度 |
| 3次多項式 | [Cubic](Proofs/Cubic.lean) の全7出力と [Rank](Proofs/Rank.lean) の `sevenLower` | 応用先のテイラー係数への変換全体 |
| 多重複素数 | [Recursive](Proofs/Recursive.lean) の `allLengths` が任意桁の係数再帰を証明。`products` が再帰コストを計算。[Multi3](Proofs/Multi3.lean) 等で1〜3桁の展開も照合 | Python の展開処理が再帰と一致することの一般証明 |
| [任意次数の積](../automatic-differentiation/higher-jets/README.md) | [TopPeel](Proofs/TopPeel.lean) の消去下限、[TopRank](Proofs/TopRank.lean) の補間、[JetsAny](Proofs/JetsAny.lean) の二項係数による最小値。[FullLine](Proofs/FullLine.lean) で両側に全係数がある一変数の最小値 | 両側に全次数がある多変数の一般式、格子点による別構成、数値安定性 |
| [ヘッセ行列と部分出力](../automatic-differentiation/higher-jets/proof.md) | [Hessian](Proofs/Hessian.lean) が任意の出力集合の下限と、全対角または全混合を含む場合の達成条件を証明 | 対角と混合が両方欠ける場合の一般的な達成、解析学上の積の微分則 |
| [任意方向の混合二階微分](../automatic-differentiation/mixed-jets/README.md) | [Jet](Proofs/Jet.lean) が係数仕様、[JetLower](Proofs/JetLower.lean) が全ての体での下限、[JetUpper](Proofs/JetUpper.lean) が標数2以外の最小性 | 標数2の上限、Python実装そのもの、解析学上の積の微分則 |
| 一次入力の混合微分 | [Optimal](Proofs/Optimal.lean) の `five` が有理数上の最小積数5を証明。[Affine](Proofs/Affine.lean) で実装由来の全成分も検査 | 浮動小数点での特殊化 |
| 4方向の全16成分 | [Four](Proofs/Four.lean) と [FourOrdered](Proofs/FourOrdered.lean) で40積2通り、[FourBound](Proofs/FourBound.lean) は非零の台から33積以上 | 正確な最小積数と数値安定性 |
| 森の混合二階 | [上限の線形包](Proofs/ForestUpper.lean)・[葉を除く下限](Proofs/Forest.lean)。[有限表への適用](Proofs/ForestTable.lean)と[14上限・11最小値](Proofs/ForestData.lean) | グラフから葉の順序への変換、残る3表の別定理への照合 |
| 各軸で欠けるXOR | [Dense](Proofs/Dense.lean) でWalsh上限、次元条件からの計数、3成分射影の階数による下限 | [一般の十分条件と16点への適用](../convolution/dense-xor/README.md)に使う外部定理・極限・有限検査 |
| 3方向の混合微分 | [Triple](Proofs/Triple.lean) の全8出力で16積の構成を検査。[Substitution](Proofs/Substitution.lean) の `squareZero` を最高添字7に適用すると15積以上 | 15積が可能かの判定 |
| [二つの隅をまとめる畳み込み](../convolution/folded-patch/README.md) | [Scale](Proofs/Scale.lean) と [Patch](Proofs/Patch.lean) で2変数の正確な倍率条件と最小8積・9積の境界 | 3変数以上の共通倍率の最小値 |
| [印の照合](../convolution/typed-match/README.md) | [TypedMatch](Proofs/TypedMatch.lean) で任意長の復元と小さい符号の衝突 | 67行との照合、追加の費用条件下での全探索はPython |
| 4タップ | [Windows](Proofs/Windows.lean) と [Rank](Proofs/Rank.lean) の `filterLower` が7積の構成と下限。[Mixed](Proofs/Mixed.lean) は混合微分付き35積の全16出力。[MixedBound](Proofs/MixedBound.lean) は21積以上 | 35積の最小性 |
| 共通平方 | [OutputBound](Proofs/OutputBound.lean) と [Shared](Proofs/Shared.lean) で一般の出力数と下限、Walsh の因数分解に使う和、補間分母の範囲。2変数の[8積](Proofs/Shared8.lean)・[9積](Proofs/Shared9.lean) の全出力と [SmallFields](Proofs/SmallFields.lean) の2変数の分母条件 | 一般上界、有限体での階数1方向の分類と次元、3変数以上の分母条件 |
| 重み付き畳み込み | [Triangle](Proofs/Triangle.lean) の `criterion` が分離条件を証明。[Interpolation](Proofs/Interpolation.lean) の `necessary` は一般下限、`sufficient` は標数0での分離時の上界、`changeOne` は1係数の変更、`four` は長さ4での8積上界。[Stress](Proofs/Stress.lean) は18件の条件判定 | 分離できない場合の厳密下限。三次方程式の解数は証明済み。残余行列空間との接続、境界ランク、有限体の別検査は未完 |
| 剰余環での観測 | [Observations](Proofs/Observations.lean) の `separate` と `recover` で半整数ずらした2つの法の互いに素性と復元の一意性。`fixed` は標数3で8乗が1となる生成元の多項式が9乗で不変。`collision` と `noDecoder` はこの例で任意の観測点の族に対する衝突と復元不能性。`obstruction` は次数比較の算術部分 | 観測写像から合同式への変換、有限体の消去多項式、局所から大域への復元、全539行の再現 |
| 整数立方体 | [Algebra](Proofs/Algebra.lean) の `integerCube` は法線が対角形のときの3積、`twoProductScale` は整除補題。[Cubes](Proofs/Cubes.lean) で係数制限を変えた全6,561表の探索と代表例2件 | Smith 標準形への変換、無制限の整数・有理ランクと最小倍率の全分類、符号付き桁表現の一般的な同値証明 |

## 信頼する部分

* [audit.py](audit.py) は読み込んだ全モジュールの名前付き定理・補題に `#print axioms` を実行する。標準の `propext`、`Classical.choice`、`Quot.sound` と明示的に許可した有限計算に限定する。`sorryAx` などが混入すれば失敗する。
* `native_decide` は Lean のコンパイラと実行環境も信頼する。直接使うのは `Cubes.distribution`、`Cubes.dyadicCounts` と各整列回路の `size_depth`、`valid`、`wiring`、`noInversion`。各 `conserve` は配線の検査だけを使って全ての有効な計算で値が保存されることを証明し、各 `sorting` は `valid`、`wiring`、`noInversion` に依存する。LRATには標準ライブラリの `LRAT.check_sound` を使う。
* 式を生成する Python は証明の対象外。SLPは元の演算順序に沿って出力ごとの依存部分を取り出す。双線形回路は有理係数の線形形式に直して分母を払う。Lean は各出力を独立の仕様と比較し、積の順序を保つ。分母を払った恒等式から元の出力を得るには、その倍率で割れる係数環が必要になる。
* 整数立方体の集計は8係数を基数64で符号付き整数に詰める。差の各桁は絶対値25以内。最下位桁が64の倍数なら0となる補題は `smallDigit`。集計値は探索した係数範囲内の結果である。
