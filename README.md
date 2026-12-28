# algorithm

アルゴリズムの発見と再発見を、検証可能な形で記録する。各分野の下に、問いごとのディレクトリを置く。

| 分野 | 記録 | このリポジトリで確かめられること |
|---|---|---|
| [FFT](fft/) | [8点 Walsh の中間値を次段で再利用](fft/partial-walsh/) | 演算数の再集計 |
| [Sorting network](sorting-network/) | [100入力・1,025比較器・28段](sorting-network/100-input/) | 全入力での正しさと規模 |
| [Matrix multiplication](matrix-multiplication/) | [2×7×13 を138乗算で計算](matrix-multiplication/2x7x13/) | 整数係数の恒等式 |
| [Bilinear complexity](bilinear-complexity/) | [係数の制約で最小乗算数が変わる条件](bilinear-complexity/dyadic-square/) | 全6,561表の分類に使う条件と件数 |
| [Automatic differentiation](automatic-differentiation/) | [超双対数の行列積を9積から7積へ](automatic-differentiation/hyper-dual/) | 恒等式・乗加算数・丸め誤差・CPU実測 |
| [Matrix multiplication](matrix-multiplication/) | [3次行列多項式とテイラー係数](matrix-multiplication/cubic-polynomial/) | 保存された7積の全係数 |
| [Matrix multiplication](matrix-multiplication/) | [多重複素数の行列積](matrix-multiplication/multicomplex/) | 再帰の展開と1〜5桁の検算 |
| [Automatic differentiation](automatic-differentiation/) | [一次入力からの混合微分を5積で計算](automatic-differentiation/affine-hyper-dual/) | 特殊化の条件と最小性 |
| [Automatic differentiation](automatic-differentiation/) | [3方向の混合微分を16積で計算](automatic-differentiation/triple-dual/) | 有理数による全512係数の検査 |
| [Convolution](convolution/) | [4タップのフィルタと混合微分](convolution/four-tap/) | 出力軸の交換と35積の検査 |
| [Bilinear complexity](bilinear-complexity/) | [共通の平方パラメータの全係数を計算](bilinear-complexity/shared-square/) | 一般の変数数での最小積数と必要な分母 |
| [Bilinear complexity](bilinear-complexity/) | [重み付き打ち切り畳み込みの最小ランク判定](bilinear-complexity/weighted-triangle/) | 7積が使えなかった16件の下限と8積の構成 |
| [Bilinear complexity](bilinear-complexity/) | [同じ剰余環での観測による復元限界](bilinear-complexity/quotient-observations/) | 539件の再計算と復元不能な10種類 |
| [Bilinear complexity](bilinear-complexity/) | [整数の2×2×2表と係数制限](bilinear-complexity/integer-cube/) | 6,561表の分類と1,040件の改善 |

[CPU 実測・生データと丸め誤差の反例](benchmarks/)

## 検証

[Lean 4 による形式化と未完の範囲](lean/README.md)に、14件の記録に対応する定理、再現手順、公理依存の監査方法をまとめた。

Python 3.10 以降の標準ライブラリを使う。ルートで次を実行すると各記録の検査を順に行う。

```sh
python3 -B check.py
```

## 追加方法

[記録のひな型](TEMPLATE.md)を `分野/短い題名/README.md` にコピーし、分野の目次と上表に載せる。
検査用のデータ、証明、`check.py` は同じ場所に置く。正しさ、比較対象への改善、最適性、先行例の有無をそれぞれ判定する。
同じ発見を複数の分野に応用した場合は元の記録にリンクする。先行例や反例が見つかったら日付と判断の変化を追記する。
