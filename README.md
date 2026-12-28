# algorithm

| 何をしたか | 詳細 |
|---|---|
| 100入力を1,025比較器・28段で整列する回路を構成した | [ソーティングネットワーク](sorting-network/100-input/README.md) |
| 2×7行列と7×13行列の積を138乗算で計算した | [長方形行列の積](matrix-multiplication/2x7x13/README.md) |
| 3次行列多項式どうしの積を16積から7積に減らした | [行列多項式](matrix-multiplication/cubic-polynomial/README.md) |
| 多重複素数の行列積を再帰的に分解し、3桁で27積を12積に減らした | [多重複素数](matrix-multiplication/multicomplex/README.md) |
| 混合二階微分を含む行列積を9回から7回に減らした | [超双対数](automatic-differentiation/hyper-dual/README.md) |
| 両入力の混合二階成分がゼロのとき、5積で微分を計算した | [一次入力の自動微分](automatic-differentiation/affine-hyper-dual/README.md) |
| 3方向の混合三階微分までの計算を27積から16積に減らした | [三階自動微分](automatic-differentiation/triple-dual/README.md) |
| 4タップフィルタと混合微分を一次入力で4位置まとめて35積で計算した | [フィルタと自動微分](convolution/four-tap/README.md) |
| FFTで8点Walsh変換の中間値を再利用し、演算数を減らした | [FFT](fft/partial-walsh/README.md) |
| 共通の平方を持つ変数の積で、最小乗算数と必要な分母を求めた | [共通の平方と補間](bilinear-complexity/shared-square/README.md) |
| 長さ4の打ち切り畳み込みを7積で計算できる重みの条件を調べた | [重み付き畳み込み](bilinear-complexity/weighted-triangle/README.md) |
| 同じ剰余環で観測を増やしても積を復元できない条件を調べた | [剰余環での復元](bilinear-complexity/quotient-observations/README.md) |
| 係数の絶対値を2まで許し、6,561表中1,040表で乗算を1回減らした | [整数の2×2×2表](bilinear-complexity/integer-cube/README.md) |
| 2×2×2表の平方で、分母の制限により乗算が増える1,024例を特定した | [二次代数の平方](bilinear-complexity/dyadic-square/README.md) |

[CPU実測](benchmarks/README.md) · [Leanによる検証](lean/README.md)
