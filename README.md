# algorithm

アルゴリズムの発見と再発見を、検証可能な形で記録する。各分野の下に、問いごとのディレクトリを置く。

| 分野 | 記録 | このリポジトリで確かめられること |
|---|---|---|
| [FFT](fft/) | [8点 Walsh の中間値を次段で再利用](fft/partial-walsh/) | 演算数の再集計 |
| [Sorting network](sorting-network/) | [100入力・1,025比較器・28段](sorting-network/100-input/) | 全入力での正しさと規模 |
| [Matrix multiplication](matrix-multiplication/) | [2×7×13 を138乗算で計算](matrix-multiplication/2x7x13/) | 整数係数の恒等式 |
| [Bilinear complexity](bilinear-complexity/) | [係数の制約で最小乗算数が変わる条件](bilinear-complexity/dyadic-square/) | 全6,561表の分類に使う条件と件数 |
| [Automatic differentiation](automatic-differentiation/) | [超双対数の行列積を9積から7積へ](automatic-differentiation/hyper-dual/) | 恒等式・乗加算数・丸め誤差・CPU実測 |

## 検証

Python 3.10 以降の標準ライブラリを使う。ルートで次を実行すると各記録の検査を順に行う。

```sh
python3 -B check.py
```

## 追加方法

[記録のひな型](TEMPLATE.md)を `分野/短い題名/README.md` にコピーし、分野の目次と上表に載せる。
検査用のデータ、証明、`check.py` は同じ場所に置く。正しさ、比較対象への改善、最適性、先行例の有無をそれぞれ判定する。
同じ発見を複数の分野に応用した場合は元の記録にリンクする。先行例や反例が見つかったら日付と判断の変化を追記する。
