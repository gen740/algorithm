# algorithm

[行列積74形状](matrix-multiplication/catalogue/README.md) と [整列回路25件](sorting-network/README.md) をはじめ、演算を減らした構成と、それ以上減らせない条件を記録する。表の左端から各問題の例、計算式、検証コードに進める。

[行列積](matrix-multiplication/README.md) · [自動微分](automatic-differentiation/README.md) · [整列](sorting-network/README.md) · [フィルタ](convolution/README.md) · [FFT](fft/README.md) · [係数の制約](bilinear-complexity/README.md)

[先行研究と新規性の検討](NOVELTY.md) · [行列積の出典と再配布条件](matrix-multiplication/catalogue/NOTICE.md) · [CPU実測](benchmarks/README.md) · [Leanの証明範囲と再現手順](lean/README.md)

**表の読み方**　比較元を下回る回路が一つ見つかると、必要な演算数の上限が下がる。「最小」と書いた箇所では、指定した計算条件でそれより少ない演算では実現できないことも示した。

**文献の読み方**　2026年12月28日に調べた範囲で、直接の比較元と近年の関連研究を併記した。年は参照した版の年で、arXiv・Hexagonのプレプリントも含む。各論文が扱う範囲と今回の検証範囲は異なる。世界初や最新順位は確定していない。

## 行列積と自動微分

最初の2行は行列の中のスカラー乗算を、以降の行は同じ寸法の行列どうしの掛け算を数える。変換や加算の費用があるため、積数と実行時間は別々に比較した。

| テーマ・詳細 | 何をしたか | 新規性の候補と根拠 | 関連論文・比較元 |
|---|---|---|---|
| [長方形行列の74形状](matrix-multiplication/catalogue/README.md) | 派生19形状を除く**55形状**で固定した比較値を改善 | 有理数の比較値も下回ったのは7形状。10×15×16で1,482→1,464乗算。[全74回路の係数を検査](matrix-multiplication/catalogue/check.py)。 | [Perminov 2026](https://arxiv.org/abs/2606.02480) · [更新版の表](https://github.com/dronperminov/FastMatrixMultiplication/blob/acc86862eef69fc63df4fdbf93be3dc3d5bf0b0c/docs/ranks.md) · [追加報告](https://github.com/dronperminov/FastMatrixMultiplication/issues/39) |
| [うち2×7×13](matrix-multiplication/2x7x13/README.md) | 2×7 と 7×13 の積を **138乗算**で計算 | 比較表の整数・有理数の上界139を1回改善。[全26出力を検証](lean/Proofs/Matrix.lean)。最小性は未確定。 | [Perminov 2026](https://arxiv.org/abs/2606.02480) · [比較表の版](https://github.com/dronperminov/FastMatrixMultiplication/blob/441aea55ff2aad364cc2cee7e0d1d77012af6bd6/docs/ranks.md) |
| [3次の行列多項式](matrix-multiplication/cubic-polynomial/README.md) | 4枚ずつの係数行列から全7係数を **16→7積**で計算 | 評価・補間は既知。探索した[係数表](matrix-multiplication/cubic-polynomial/products.json)を行列積と微分に適用。768角で38.88→24.23 ms、256角では逆転。 | [Hyun ほか 2019](https://arxiv.org/pdf/1905.04356#page=2) · [Nanniyur・Jayanti 2026](https://arxiv.org/abs/2603.14038) |
| [多重複素数](matrix-multiplication/multicomplex/README.md) | 虚数単位が3個のとき実行列積を **27→12回**に削減 | 成分分解は既知。探索で得た2分岐の規則を読み直し、[任意の桁数での係数と積数](lean/Proofs/Recursive.lean)を検証。 | [Courchesne・Tremblay 2025](https://arxiv.org/abs/2405.04683) |
| [任意次数の行列積の微分](automatic-differentiation/higher-jets/README.md) | 3変数で左が一次、右が三階まで任意なら、値から三階まで全20出力を **50→30積** | [次数と入力位置ごとに最小値を証明](lean/Proofs/JetsAny.lean)。左右とも全次数にすると[一変数三階で式が破れる](lean/Proofs/FullLine.lean)。[既報との境界](automatic-differentiation/higher-jets/prior-art.md) | [van der Hoeven・Lecerf §5.2](https://www.texmacs.org/joris/sparsemult/sparsemult_bis.pdf#page=15) · [消去法 §3](https://arxiv.org/pdf/1504.03732#page=9) |
| [ヘッセ行列と部分出力](automatic-differentiation/higher-jets/proof.md) | 12変数の全二階で **325→247積**。全混合を求めるとき最後の対角が追加費用ゼロになる条件を特定 | [二つの出力条件で最小性を証明](lean/Proofs/Hessian.lean)。複素数上の全対角版は既報から導ける。部分出力の[1積差を検討](automatic-differentiation/higher-jets/prior-art.md) | [Bläser の下限・Zuiddam 定理4](https://arxiv.org/pdf/1504.05597#page=4) · [Liu 定理1.2](https://hexagonmath.org/pdf/2611.01113v1#page=1) |
| [任意方向の混合二階微分](automatic-differentiation/mixed-jets/README.md) | 12方向で、一次入力なら **157→80積**、両側に混合入力があれば **289→212積** | 左右で異なる混合入力集合にも[最小積数を証明](lean/Proofs/JetUpper.lean)。独立な混合入力が1個増すごとに1積増える。[既報との境界](automatic-differentiation/mixed-jets/prior-art.md) | [Liu 2026 定理1.2](https://hexagonmath.org/pdf/2611.01113v1#page=1) · [Bläserの下限](https://arxiv.org/pdf/1504.05597#page=4) |
| [混合二階微分](automatic-differentiation/hyper-dual/README.md) | 値・2方向の一次微分・混合微分を **9→7積**で計算 | 7積の原理は既知。行列への適用と誤差対策が比較点。[同一BLASでの実測](automatic-differentiation/hyper-dual/measurements.md)と[精度の反例](automatic-differentiation/hyper-dual/stability.md)を記録。 | [Yu ほか 2009](https://arxiv.org/abs/0910.0986) · [Park・Kim 2025](https://doi.org/10.3390/math13243909) |
| [一次入力の微分](automatic-differentiation/affine-hyper-dual/README.md) | 入力に混合二階成分がないとき **5積**で計算 | ゼロになる2積を除いた特殊化。有理数上では[4積が不可能で5積が最小](lean/Proofs/Optimal.lean)。この特殊化の初出は未確認。 | [Park・Kim 2025](https://doi.org/10.3390/math13243909)（超双対数の基礎） |
| [混合四階微分と W 状態](automatic-differentiation/four/README.md) | 4方向の全16出力を **81→40積**。3方向と1方向に分けると48積 | 同じ3軸にまとめた4コピーについて[下限33](lean/Proofs/FourBound.lean)と[上限40](lean/Proofs/Four.lean)。分母8の別解と丸め誤差の反例も収録。最小値は未決定 | [Zuiddam 表2](https://arxiv.org/pdf/1504.05597#page=7) · [Canino ほか 2025](https://arxiv.org/abs/2512.05828) |
| [必要な混合微分が森を作る場合](automatic-differentiation/forest/README.md) | 分割・削除・約数の14件で合計 **235→188積** | 森の各辺に2積が必要。[11件で最小性](lean/Proofs/ForestData.lean)。三角形で一般式が破れる | [消去法の命題3.1](https://arxiv.org/pdf/1504.03732#page=8) · [Bläser の下限](https://arxiv.org/pdf/1504.05597#page=4) |
| [混合三階微分](automatic-differentiation/triple-dual/README.md) | 3方向、全8成分を **27→16積**で計算 | 16というランクは既知。有理係数で行列の積順序を保ち、[全8出力を検証](lean/Proofs/Triple.lean)。 | [Zuiddam 2017・定理12](https://arxiv.org/pdf/1504.05597#page=8) · [Canino ほか 2025](https://arxiv.org/abs/2512.05828)（一般の上界） |

## 整列と信号処理

[整列回路の全21入力幅・25回路と先行研究](sorting-network/README.md)。表の「個」は比較器数。「段」は並列実行時の最長の依存経路を表す。

| テーマ・詳細 | 何をしたか | 新規性の候補と根拠 | 関連論文・比較元 |
|---|---|---|---|
| [35・36入力](sorting-network/shallow/README.md) | 15段のまま **234→226個、243→240個** | 両回路の全入力を検証。36入力では元の順序を保って比較器を何個まとめて消しても失敗する。 | [Akiba 2026・表1](https://hexagonmath.org/pdf/2612.05752v1#page=1) |
| [49入力](sorting-network/shallow/README.md) | 18段で **387→375→374個** | 論文の後に公開された375個からさらに1個削減。残る比較器の順序を保った削除では改善できない。 | [Akiba 2026](https://hexagonmath.org/2612.05752v1) · [Pursley v1.3.0](https://doi.org/10.5281/zenodo.25575446) |
| [100入力の2回路](sorting-network/100-input/README.md) | 1,031個・32段から **1,025個・28段** または **1,029個・26段** | 前半固定で末尾97個は最小。12本の合流部では到達する35状態を全検査。[両版の整列と保存をLeanで証明](lean/README.md)。 | [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) · [Akiba 表1](https://hexagonmath.org/pdf/2612.05751v1#page=2) |
| [100入力の平均交換回数](sorting-network/100-input/swaps.md) | 比較器数と段数を保ち **27.52%・30.23%削減** | 各回路の入力ラベルを変える範囲で最小。異なる値の一様順列について有理数で下界と一致。 | [Dobbelaere の平均交換回数表](https://bertdobbelaere.github.io/sorting_networks_avgswaps.html) |
| [112〜4,096入力](sorting-network/large/README.md) | 192入力で **2,527個・40→37段**。4,096入力で **20個・7段減** | 192入力の従来の37段版からも2個減。761・768・1,536入力には段数を増やして個数を減らした例もある。 | [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) · [Akiba 表1](https://hexagonmath.org/pdf/2612.05751v1#page=2) |
| [16,384〜524,288入力](sorting-network/large/README.md) | 最大例で **43,848,909個・212段** | 表1から1,566個・3段減。うち1,536個は2,048入力の改善を256列に適用した分。合成証明と全配線を照合。 | [Young Merge](https://doi.org/10.5281/zenodo.25304469) · [Akiba 表1](https://hexagonmath.org/pdf/2612.05751v1#page=2) |
| [印の重なりを1列の畳み込みで判別](convolution/typed-match/README.md) | 任意長で67判定を保ち、入力符号の最大値を **19→7** に縮小 | [7で足り、6以下は衝突](lean/Proofs/TypedMatch.lean)。最小費用と同点数も1〜4本まで求めると、最小の最大値は順に7、12、18、19。 | [元の67判定](convolution/typed-match/joint.tsv) · [Bringmannら 2022](https://doi.org/10.1137/1.9781611977073.119)（疎な畳み込み） |
| [2×2の畳み込み](convolution/folded-patch/README.md) | 右上と左下をまとめた8出力を最小 **9積または8積** で計算 | [整数だけなら9積、2と3で割れれば8積](lean/Proofs/Patch.lean)。共通の平方の証明から導いた応用。 | [Wangら 2025](https://doi.org/10.3390/e27050506)（2次元の部分積共有） |
| [各軸で異なる成分を消すXOR](convolution/dense-xor/README.md) | 16点の各軸から**任意の5点**を消しても境界ランク16 | 一般の個数条件と[8,764行列の検査](convolution/dense-xor/check.py)。[Leanは部分証明](lean/Proofs/Dense.lean) | [Lovitz・Petrov 定理4](https://arxiv.org/pdf/2103.15633#page=5) · [Koszul型の行列化](https://arxiv.org/abs/2411.14344) |
| [1成分を除いたXOR畳み込み](convolution/punctured-xor/README.md) | 7成分で **29→14→最小8積**。任意のビット数でも、非零の1点を除いて積数は減らない（2ビット以上） | [任意次元の上限と下限](lean/Proofs/Puncture.lean)。既知の交換条件でも下限が出る。除算なしの6例も検算 | [Landsberg・Michałek §2.1](https://arxiv.org/pdf/1504.03732#page=4) |
| [3点の反周期畳み込み](convolution/wrap-three/README.md) | 整数係数で非零倍率を指定すると、3の倍数なら **最小4積**、それ以外は **最小5積** | [倍率の必要十分条件](lean/Proofs/Wrap.lean)。有理数上の4積の原理は既知。整数倍率での明記は未確認 | [Winograd型の方法](https://encyclopediaofmath.org/wiki/Winograd_small_convolution_algorithm) · [Ye・Lim §8](https://arxiv.org/pdf/1601.00292#page=20) |
| [4タップフィルタ](convolution/four-tap/README.md) | 一次入力の4位置と混合微分を **112→35積**で計算 | 既知の7積フィルタと5積微分を組み合わせた。[全16出力](lean/Proofs/Mixed.lean)と[21積の下限](lean/Proofs/MixedBound.lean)を検証。最小性は未確定。 | [Lavin・Gray 2015](https://arxiv.org/abs/1509.09308) · [Lohia 2025](https://arxiv.org/abs/2512.18453)（変換の安定性） |
| [FFT](fft/partial-walsh/README.md) | 8点Walsh変換の中間値を次段で再利用 | 1,024点で再利用だけの差は実入力16回、複素入力12回。[8点の恒等式](lean/Proofs/Walsh.lean)と[演算数](lean/Proofs/FFT.lean)を検証。DFT全体は未証明。 | [Linzer・Feig 1993](https://doi.org/10.1090/S0025-5718-1993-1159169-0) · [Bergach 2026](https://arxiv.org/abs/2604.00567)（FMAの使い方） |

## 乗算数と係数の制約

| テーマ・詳細 | 何をしたか | 新規性の候補と根拠 | 関連論文・比較元 |
|---|---|---|---|
| [低階数の基底で281問を再検査](bilinear-complexity/slice-bases/README.md) | 35種類・89問で改善し、保存最良の合計 **3,584→3,072積** | [89式の全係数と28問の最小性](lean/Proofs/SliceData.lean)を検証。訓練記録への追加探索。[既報との対応](bilinear-complexity/slice-bases/prior-art.md) | [Nakatsukasa ほか §2](https://arxiv.org/pdf/1503.08601#page=7) |
| [3要素の置換の合成](bilinear-complexity/slice-bases/permutations.md) | 34積から10積へ。4成分に共通の2×2行列積を取り出し **最小9積** | [8積が不可能な直接証明](lean/Proofs/Relabel.lean)。値は既知。係数表からの識別手順が比較対象 | [Pospelov 定理7](https://arxiv.org/pdf/1003.4679#page=9) |
| [共通の平方と補間](bilinear-complexity/shared-square/README.md) | 同じ平方を持つ変数の積を全係数まで復元し、必要な分母を調べた | [2変数の8積で可能な共通倍率は12の倍数だけ](lean/Proofs/Scale.lean)。[6倍を排除する理由](bilinear-complexity/shared-square/field-audit.md#なぜ6倍では足りないか)。3変数の20積には2・3・5が必要。[任意の手法に及ぶ分母の条件](bilinear-complexity/shared-square/field-audit.md)が候補。[文献との比較](bilinear-complexity/shared-square/prior-art.md)あり。 | [Wang 2026](https://arxiv.org/abs/2603.07280)（有限体での下限） |
| [重み付き畳み込み](bilinear-complexity/weighted-triangle/README.md) | 長さ4の18例で、7積を転用できた2例と残り16例を分けた | 重みの配置だけで最小積数への到達を判定する条件が候補。[8積上界](lean/Proofs/Interpolation.lean)は形式化済み。16例の7積不可能性は文書での証明。 | [Gharahi・Lysikov 2024](https://arxiv.org/abs/2211.00652) · [Josefsson 2026](https://hexagonmath.org/2612.04416v1)（4×4×4の最大ランク） |
| [剰余環での復元](bilinear-complexity/quotient-observations/README.md) | 同じ環の中で観測を増やしても積を復元できない条件を調べた | 分母を2のべきに限ると77種類中10種類で復元不能。2種類の関係で[失敗する長さの式](bilinear-complexity/quotient-observations/README.md#失敗する長さの閉じた式)を導いた。 | [Al-Ezeh ほか 2021](https://arxiv.org/abs/1910.00238) · [Werner 2026](https://arxiv.org/abs/2608.25853)（零多項式の関連研究） |
| [整数の2×2×2表](bilinear-complexity/integer-cube/README.md) | 使える係数の絶対値を1から2に広げ、**1,040表**で1積削減 | 6,561表を[全列挙](lean/Proofs/Cubes.lean)。3→2積が896表、4→3積が144表。整数係数の制限別の分布が比較点。 | [Sumi ほか 2013](https://arxiv.org/abs/1306.0708) · [Odagiri 2026](https://hexagonmath.org/2612.08196v2)（体上のランク） |
| [二次代数の平方](bilinear-complexity/dyadic-square/README.md) | 同じ6,561表を平方し、分母制限の影響を調べた | 有理数から分母が2のべきの係数に移すと、**1,024表**で必要な積が増える。下限の理論は既知。[分類の前提と件数](lean/Proofs/Cubes.lean)を検査。 | [Zuiddam 2017](https://arxiv.org/pdf/1504.05597#page=8) · [Wang 2026](https://arxiv.org/abs/2603.07280)（有限体への還元に関連） |

## 手元で検証する

Python 3.10以降の標準ライブラリで、各テーマの検査を実行する。

```sh
python3 -E -B -S check.py
```

[大規模整列20回路の証明再生](sorting-network/large/README.md#再現手順)、[平均交換回数](sorting-network/100-input/swaps.md#再現手順)、[CPUの再測定](benchmarks/README.md)、[Leanのビルドと監査](lean/README.md)は追加手順がある。新しい結果を追加するときは[記録のひな型](TEMPLATE.md)を使う。
