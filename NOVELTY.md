# 新規性と先行研究

[研究記録の一覧に戻る](README.md) · [Leanの検証範囲](lean/README.md)

2026-12-28 時点の各記録に基づく。ここでの「候補」は、先行研究と照合したい具体的な主張を指す。証明の有無と、同じ結果がすでに発表されているかは別々に判定する。

## 何を新規性の候補とするか

| 分野 | 比較する主張 | 比較の限界 |
|---|---|---|
| [4方向の混合微分](automatic-differentiation/four/README.md) | 3者に束ねた W 状態4組の対称40項と共通分母8の40積 | [既報の一般式](https://arxiv.org/abs/2512.05828)から得られる48を下回る。12軸のままのランクは別問題。33〜40のどこが最小か未決定 |
| [森での最小性](automatic-differentiation/forest/README.md) | 頂点・辺・孤立点と左右の二階入力で決まる厳密な積数 | 消去法は既知。14件は事後選択で、軸交換の例も含む |
| [欠損XORの境界ランク](convolution/dense-xor/README.md) | 欠損数による条件、16点で各5点を除く場合 | 分割定理から得る厳密ランクと、行列化で得る境界ランクは根拠が異なる |
| [低階数の基底と置換の合成](bilinear-complexity/slice-bases/README.md) | 281問での独立検算と、行列積の共有による10→9積 | [基底を選ぶ原理、置換の9積はいずれも既知](bilinear-complexity/slice-bases/prior-art.md)。4枚の因子共有の検出手順は初出未確認 |
| [1点を除いたXOR畳み込み](convolution/punctured-xor/README.md) | 任意次元での最小値。別の6例に区間和と例外処理で除算なしの構成 | [最小値は既存の交換条件とゼロ埋めから導ける](bilinear-complexity/slice-bases/prior-art.md)。整数構成の最小性は未確定 |
| [3点の反周期畳み込み](convolution/wrap-three/README.md) | [非零整数倍率により最小4積と5積を区別](lean/Proofs/Wrap.lean) | 体上の下限は既知。倍率ごとの同じ記述は未確認だが、既存原理から短く導出できる |
| [長方形行列積](matrix-multiplication/catalogue/README.md) | 74形状のうち派生を除く55形状で係数条件ごとの上界を改善。うち7形状は有理数の上界も改善 | 複数の旧回路を部品に使う。記録時の比較表に対する差 |
| [整列回路](sorting-network/README.md) | 21入力幅の25回路でサイズ・段数を固定した比較。100入力は固定末尾の下界と入力ラベルの最適化も検証 | 同一部品を反復した結果を含む。全体の最適性は未確定 |
| [FFT](fft/partial-walsh/README.md) | 8点変換の中間値を次段に渡したときの演算数 | 局所恒等式を確認。DFT全体の同一性と実機の効果は未確定 |
| [印の照合](convolution/typed-match/README.md) | 同じ積和で67出力を保つ最小の最大符号は7。費用の復号も要求したときの境界を全探索した | 左右共通の正整数符号で、空白は0。67出力中63個は同じ判定の変種。符号の最大値を測る |
| [二つの隅をまとめる畳み込み](convolution/folded-patch/README.md) | 2×2入力の8出力の最小積数を、係数条件ごとに決定 | 共通平方の定理の応用。独立した新定理として重複計上しない |
| [任意次数の行列積の微分](automatic-differentiation/higher-jets/README.md) | 低次部分の次数の和が k のとき、出力数に左右の独立な k 次入力数を足した値が[厳密な最小](lean/Proofs/JetsAny.lean) | [補間と消去は既知](automatic-differentiation/higher-jets/prior-art.md)。任意位置の追加入力を許す同一の主張は未確認。左右とも全次数の一般化には[反例](lean/Proofs/FullLine.lean) |
| [ヘッセ行列の部分出力](automatic-differentiation/higher-jets/proof.md) | 全混合を含み対角が欠けるとき、[出力数と独立二階入力数の和にもう1積が必要](lean/Proofs/Hessian.lean) | [複素数上での既報下限との比較](automatic-differentiation/higher-jets/prior-art.md)。全対角版の最小値は既存定理から導ける |
| [任意方向の混合二階微分](automatic-differentiation/mixed-jets/README.md) | 値・全一次・異なる方向の全二階を求める最小積数を、左右の独立な入力集合ごとに[Leanで決定](lean/Proofs/JetUpper.lean) | [符号評価は既知で、3方向の下限も既報から導ける](automatic-differentiation/mixed-jets/prior-art.md)。任意の入力集合に対する一般式の優先権は未確定 |
| [フィルタと混合微分](convolution/four-tap/README.md) | 既知の7積のフィルタに5積の特殊化を組み合わせ、4位置を35積で計算 | 21積以上を証明。35積の最小性や初出は未確定 |
| [代数と係数の条件](bilinear-complexity/README.md) | 特定の演算回数が可能になる条件や、どの観測でも失敗する条件 | 以下に一般の主張と個別に形式化した範囲を分けて示す |

## 分母と最小乗算数

**新規性を調べたいのは、どんな双線形アルゴリズムを使っても避けられない分母の条件。** ある補間公式の途中に5で割る操作があっても、別の公式なら不要かもしれない。この可能性まで考える。

変数 $x_1,\ldots,x_h$ がすべて $x_i^2=D$ を満たすとする。同じ左右入力を使い、積を $D$ の多項式として全係数まで求める。左右の線形形式を掛ける回数を数える。

| 変数数 | 有理数上の最小積数 | その積数を達成するために分母に必要な素数 |
|---:|---:|---|
| 2 | 8 | 2, 3 |
| 3 | 20 | 2, 3, 5 |
| 4 | 48 | 2, 3, 5, 7 |

**2変数では倍率そのものまで確定した。** 整数係数の8積で全出力を d 倍して返せるのは [12 が d を割る場合に限る](lean/Proofs/Scale.lean)。これは分母に許す素数を決める条件より強く、6倍と12倍を区別できる。[4の倍数になる関係の証明](bilinear-complexity/shared-square/field-audit.md#なぜ6倍では足りないか)を参照。先行例との一致は未確定。

**一般式。** $h\ge 2$ で目標は $M=(h+2)2^{h-1}$ 積。整数から出発して指定した素数だけで割れるようにすると、$2h-1$ 以下の全素数を許すことが、$M$ 積を達成する必要十分条件となる。$h=1$ は例外で、除算なしで3積。

**既知の部分と検証範囲。** 出力数と有理数上の最小積数の一致は、既知の補間原理から短く導ける。分母の必要性は、許していない素数を法として、利用できる階数1の行列が張る空間を調べる議論に依存する。Leanでは[2変数の必要十分条件](lean/Proofs/SmallFields.lean)の両方向、一般の下限と補間の一部を証明した。3変数以上の分母の条件は文書の証明。

[問題と構成](bilinear-complexity/shared-square/) · [先行研究と反証条件](bilinear-complexity/shared-square/prior-art.md) · [有限体と分母の証明](bilinear-complexity/shared-square/field-audit.md) · [Leanの下限](lean/Proofs/OutputBound.lean)

## 重みと乗算数

**新規性の候補は、重み付き打ち切り畳み込みが最小の $2n-1$ 積に届く条件を、重みだけから判定できること。** 長さ4の実験では、各次数で係数の顔ぶれを変えずに位置だけを入れ替えた。18通りのうち2通りで元の7積を使えた。

一般の非零重みが $w_{ij}=x_i y_j z_{i+j}$ と分離できれば、入力と出力の倍率を調整して普通の多項式積を使える。候補となる主張の核心は逆向きにもある。分離に失敗すると、左右に自由な線形結合を許しても $2n-1$ 積には届かないという主張である。

**検証範囲。** 一般下限と補間は既知の手法を使う。Leanでは分離条件、一般下限、分離時の上界、1係数の補正、長さ4での8積上界を検証した。残る16例で7積が不可能という結論には、[長さ4の下限の議論](bilinear-complexity/weighted-triangle/README.md#核心となる長さ4の下界)が必要で、形式化は途中。

[命題と先行研究](bilinear-complexity/weighted-triangle/README.md#先行研究と検証) · [18例の元データ](bilinear-complexity/weighted-triangle/stress.tsv) · [Leanの構成](lean/Proofs/Interpolation.lean)

## 観測の限界

**新規性の候補は、同じ剰余環で観測を何回増やしても復元できない長さを式で判定したこと。** 例として $x^8=1$ のとき、法3でどの観測点 $w$ も $w^9=w$ を満たす。したがって $T^9$ と $T$ を区別できない。分母に2のべきしか許さない線形復元が存在すると、法3でも復元できるはずなので矛盾する。

**既知の部分と検証範囲。** 零多項式の理論と中国剰余定理が土台になる。調べた77種類中10種類で障害があった。特に $x^n=1$ と $x^n=x$ の失敗長の式について同じ記述を確認できていない。Leanでは上の法3の例で任意の観測点の族からの復元不能性と、有理数上で半整数ずらした2つの剰余から復元が一意になることを証明した。有限体での一般判定と整数への持ち上げは文書での証明。

[失敗する長さの式](bilinear-complexity/quotient-observations/README.md#失敗する長さの閉じた式) · [追試と先行研究](bilinear-complexity/quotient-observations/README.md#追試と先行研究) · [Leanの証明](lean/Proofs/Observations.lean)

## 整数係数の制限

**新規性の候補は、小さな係数だけで最小積数に届く範囲を、全6,561表について分類したこと。** 左右2入力・2出力の表の8係数を $0,\pm1$ から選ぶ。計算に使う左右の線形形式と出力の復元係数について、絶対値の上限を1から2に広げた。

| 改善前 | 改善後 | 表の数 |
|---:|---:|---:|
| 3積 | 2積 | 896 |
| 4積 | 3積 | 144 |

**既知の部分と検証範囲。** 行列束の判別式とSmith標準形には先行研究がある。Leanでは上の有限集計と代表例の分解を検証した。任意の整数係数を許してもこれ以上減らないという全分類には、文書での議論が残る。[二次代数の平方](bilinear-complexity/dyadic-square/)は同じ6,561表を平方してから調べた別の問題で、改善件数は1,024件になる。

[代表例](bilinear-complexity/integer-cube/README.md#4積で残った2系統の証人) · [検査と先行研究](bilinear-complexity/integer-cube/README.md#検査と先行研究) · [Leanの集計](lean/Proofs/Cubes.lean)

## 既知の分解を使った応用

[混合二階微分の7積](automatic-differentiation/hyper-dual/)では、分解の数学的原理に先行例がある。調べたい点は、行列の積順序を保ち、倍率調整や誤差対策を含めて自動微分に使った実装にどこまで先行例があるか。最小積数の証明や特定のCPUでの高速化だけから優先権は判断できない。

[7積と5積の最小性](lean/Proofs/Optimal.lean) · [速度比較](automatic-differentiation/hyper-dual/measurements.md) · [精度が崩れる条件](automatic-differentiation/hyper-dual/stability.md) · [一覧に戻る](README.md)
