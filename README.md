# algorithm

各分野の計算について、**何を改善したか、何が既知か、何を検証したか**をまとめた。左端のリンクから各テーマの式・実装・再現手順へ進める。

[行列積と自動微分](#行列積と自動微分) · [整列と信号処理](#整列と信号処理) · [乗算数と係数の制約](#乗算数と係数の制約) · [CPU実測](benchmarks/README.md) · [Leanの証明範囲](lean/README.md)

**文献の読み方**　2026年12月28日に調べた範囲で、直接の比較元と近年の関連研究を併記した。年は参照した版の年で、arXiv・Hexagonのプレプリントも含む。各論文が扱う範囲と今回の検証範囲は異なる。世界初や最新順位は確定していない。

## 行列積と自動微分

「積」は同じ寸法の行列どうしの掛け算1回を指す。最初の行はスカラー乗算を数える。変換や加算の費用があるため、積数と実行時間は別々に比較した。

| テーマ・詳細 | 何をしたか | 新規性の候補と根拠 | 関連論文・比較元 |
|---|---|---|---|
| [長方形行列](matrix-multiplication/2x7x13/README.md) | 2×7 と 7×13 の積を **138乗算**で計算 | 比較表の整数・有理数の上界139を1回改善。[全26出力を検証](lean/Proofs/Matrix.lean)。最小性は未確定。 | [Perminov 2026](https://arxiv.org/abs/2606.02480) · [比較表の版](https://github.com/dronperminov/FastMatrixMultiplication/blob/441aea55ff2aad364cc2cee7e0d1d77012af6bd6/docs/ranks.md) |
| [3次の行列多項式](matrix-multiplication/cubic-polynomial/README.md) | 4枚ずつの係数行列から全7係数を **16→7積**で計算 | 評価・補間は既知。探索した[係数表](matrix-multiplication/cubic-polynomial/products.json)を行列積と微分に適用。768角で38.88→24.23 ms、256角では逆転。 | [Hyun ほか 2019](https://arxiv.org/pdf/1905.04356#page=2) · [Nanniyur・Jayanti 2026](https://arxiv.org/abs/2603.14038) |
| [多重複素数](matrix-multiplication/multicomplex/README.md) | 虚数単位が3個のとき実行列積を **27→12回**に削減 | 成分分解は既知。探索で得た2分岐の規則を読み直し、[任意の桁数での係数と積数](lean/Proofs/Recursive.lean)を検証。 | [Courchesne・Tremblay 2025](https://arxiv.org/abs/2405.04683) |
| [混合二階微分](automatic-differentiation/hyper-dual/README.md) | 値・2方向の一次微分・混合微分を **9→7積**で計算 | 7積の原理は既知。行列への適用と誤差対策が比較点。[同一BLASでの実測](automatic-differentiation/hyper-dual/measurements.md)と[精度の反例](automatic-differentiation/hyper-dual/stability.md)を記録。 | [Yu ほか 2009](https://arxiv.org/abs/0910.0986) · [Park・Kim 2025](https://doi.org/10.3390/math13243909) |
| [一次入力の微分](automatic-differentiation/affine-hyper-dual/README.md) | 入力に混合二階成分がないとき **5積**で計算 | ゼロになる2積を除いた特殊化。有理数上では[4積が不可能で5積が最小](lean/Proofs/Optimal.lean)。この特殊化の初出は未確認。 | [Park・Kim 2025](https://doi.org/10.3390/math13243909)（超双対数の基礎） |
| [混合三階微分](automatic-differentiation/triple-dual/README.md) | 3方向、全8成分を **27→16積**で計算 | 16というランクは既知。有理係数で行列の積順序を保ち、[全8出力を検証](lean/Proofs/Triple.lean)。 | [Zuiddam 2017・定理12](https://arxiv.org/pdf/1504.05597#page=8) · [Canino ほか 2025](https://arxiv.org/abs/2512.05828)（一般の上界） |

## 整列と信号処理

[整列回路の全21入力幅・25回路と先行研究](sorting-network/README.md)。表の「個」は比較器数。「段」は並列実行時の最長の依存経路を表す。

| テーマ・詳細 | 何をしたか | 新規性の候補と根拠 | 関連論文・比較元 |
|---|---|---|---|
| [35・36入力](sorting-network/shallow/README.md) | 15段のまま **234→226個、243→240個** | 両回路の全入力を検証。36入力では元の順序を保って比較器を何個まとめて消しても失敗する。 | [Akiba 2026・表1](https://hexagonmath.org/pdf/2612.05752v1#page=1) |
| [49入力](sorting-network/shallow/README.md) | 18段で **387→375→374個** | 論文の後に公開された375個からさらに1個削減。374個のどの部分列でも短くすると失敗する。 | [Akiba 2026](https://hexagonmath.org/2612.05752v1) · [Pursley v1.3.0](https://doi.org/10.5281/zenodo.25575446) |
| [100入力の2回路](sorting-network/100-input/README.md) | 1,031個・32段から **1,025個・28段** または **1,029個・26段** | 前半固定で末尾97個は最小。12本の合流部では到達する35状態を全検査。[28段版のLean証明](lean/Proofs/Order.lean)あり。 | [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) · [Akiba 表1](https://hexagonmath.org/pdf/2612.05751v1#page=2) |
| [100入力の平均交換回数](sorting-network/100-input/swaps.md) | 比較器数と段数を保ち **27.52%・30.23%削減** | 各回路の入力ラベルを変える範囲で最小。異なる値の一様順列について有理数で下界と一致。 | [Dobbelaere の平均交換回数表](https://bertdobbelaere.github.io/sorting_networks_avgswaps.html) |
| [112〜4,096入力](sorting-network/large/README.md) | 192入力で **2,527個・40→37段**。4,096入力で **20個・7段減** | 192入力の従来の37段版からも2個減。761・768・1,536入力には段数を増やして個数を減らした例もある。 | [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) · [Akiba 表1](https://hexagonmath.org/pdf/2612.05751v1#page=2) |
| [16,384〜524,288入力](sorting-network/large/README.md) | 最大例で **43,848,909個・212段** | 表1から1,566個・3段減。うち1,536個は2,048入力の改善を256列に適用した分。合成証明と全配線を照合。 | [Young Merge](https://doi.org/10.5281/zenodo.25304469) · [Akiba 表1](https://hexagonmath.org/pdf/2612.05751v1#page=2) |
| [4タップフィルタ](convolution/four-tap/README.md) | 一次入力の4位置と混合微分を **112→35積**で計算 | 既知の7積フィルタと5積微分を組み合わせた。[全16出力を検証](lean/Proofs/Mixed.lean)。組み合わせの初出と最小性は未確認。 | [Lavin・Gray 2015](https://arxiv.org/abs/1509.09308) · [Lohia 2025](https://arxiv.org/abs/2512.18453)（変換の安定性） |
| [FFT](fft/partial-walsh/README.md) | 8点Walsh変換の中間値を次段で再利用 | 1,024点で再利用だけの差は実入力16回、複素入力12回。[演算数の集計](lean/Proofs/FFT.lean)まで検証。DFTとの等価性は未検証。 | [Linzer・Feig 1993](https://doi.org/10.1090/S0025-5718-1993-1159169-0) · [Bergach 2026](https://arxiv.org/abs/2604.00567)（FMAの使い方） |

## 乗算数と係数の制約

| テーマ・詳細 | 何をしたか | 新規性の候補と根拠 | 関連論文・比較元 |
|---|---|---|---|
| [共通の平方と補間](bilinear-complexity/shared-square/README.md) | 同じ平方を持つ変数の積を全係数まで復元し、必要な分母を調べた | 3変数の20積には2・3・5が必要。[任意の手法に及ぶ分母の条件](bilinear-complexity/shared-square/field-audit.md)が候補。[文献との比較](bilinear-complexity/shared-square/prior-art.md)あり。 | [Wang 2026](https://arxiv.org/abs/2603.07280)（有限体での下限） |
| [重み付き畳み込み](bilinear-complexity/weighted-triangle/README.md) | 長さ4の18例で、7積を転用できた2例と残り16例を分けた | 重みの配置だけで最小積数への到達を判定する条件が候補。[8積上界](lean/Proofs/Interpolation.lean)は形式化済み。16例の7積不可能性は文書での証明。 | [Gharahi・Lysikov 2024](https://arxiv.org/abs/2211.00652) · [Josefsson 2026](https://hexagonmath.org/2612.04416v1)（4×4×4の最大ランク） |
| [剰余環での復元](bilinear-complexity/quotient-observations/README.md) | 同じ環の中で観測を増やしても積を復元できない条件を調べた | 分母を2のべきに限ると77種類中10種類で復元不能。2種類の関係で[失敗する長さの式](bilinear-complexity/quotient-observations/README.md#失敗する長さの閉じた式)を導いた。 | [Al-Ezeh ほか 2021](https://arxiv.org/abs/1910.00238) · [Werner 2026](https://arxiv.org/abs/2608.25853)（零多項式の関連研究） |
| [整数の2×2×2表](bilinear-complexity/integer-cube/README.md) | 使える係数の絶対値を1から2に広げ、**1,040表**で1積削減 | 6,561表を[全列挙](lean/Proofs/Cubes.lean)。3→2積が896表、4→3積が144表。整数係数の制限別の分布が比較点。 | [Sumi ほか 2013](https://arxiv.org/abs/1306.0708) · [Odagiri 2026](https://hexagonmath.org/2612.08196v2)（体上のランク） |
| [二次代数の平方](bilinear-complexity/dyadic-square/README.md) | 同じ6,561表を平方し、分母制限の影響を調べた | 有理数から分母が2のべきの係数に移すと、**1,024表**で必要な積が増える。下限の理論は既知。[分類の前提と件数](lean/Proofs/Cubes.lean)を検査。 | [Zuiddam 2017](https://arxiv.org/pdf/1504.05597#page=8) · [Wang 2026](https://arxiv.org/abs/2603.07280)（有限体への還元に関連） |

[記録のひな型](TEMPLATE.md) · [検証手順と未完の証明](lean/README.md)
