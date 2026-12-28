# algorithm

**どの条件を変えれば、計算をもっと短くできるか。** 14件の研究記録を、数学的な新規性の候補、既存の上界を改善した回路、既知の手法の応用に分けて紹介する。

[新規性と先行研究](NOVELTY.md) · [回路の比較](#回路の比較) · [応用と再発見](#応用と再発見) · [CPU実測](benchmarks/) · [Leanの証明範囲](lean/README.md)

## 新規性の候補

**最小の乗算数を達成するには、どの素数で割る必要があるか。**

例えば、[3変数の平方](bilinear-complexity/shared-square/)がすべて同じパラメータになるとする。積の全係数を求めるとき、2と3でしか割れない場合は20積では足りない。5でも割れるようにすると、ちょうど20積で済む。この境界を任意の変数数で特定したのが、今回の注目点だ。

[3変数の例と一般式](NOVELTY.md#分母と最小乗算数) · [先行研究との比較](bilinear-complexity/shared-square/prior-art.md) · [証明](bilinear-complexity/shared-square/field-audit.md)

| ほかの候補 | 何が分かったか |
|---|---|
| [重み付き畳み込み](NOVELTY.md#重みと乗算数) | 同じ係数を並べ替えた18例で、7積を転用できた2例と残り16例を分ける条件を見つけた。 |
| [剰余環での復元](NOVELTY.md#観測の限界) | 分母を2のべきに限ると、77種類中10種類は同じ環で観測を増やし続けても復元できない。 |
| [整数係数の制限](NOVELTY.md#整数係数の制限) | 使える係数の絶対値を1から2に広げると、6,561表のうち1,040表で乗算が1回減る。 |

これらは文献調査を続けている候補。各リンク先に、既知の結果との差と、Leanで検証できた範囲を記した。

## 回路の比較

| 対象 | 記録時の比較対象 | 保存した回路 | 検証 |
|---|---:|---:|---|
| [100入力ソート](sorting-network/100-input/) | 1,031比較器・32段 | **1,025比較器・28段** | [任意の全順序で整列と値の保存](lean/Proofs/Order.lean) |
| [2×7 と 7×13 の行列積](matrix-multiplication/2x7x13/) | 139乗算 | **138乗算** | [全26出力の恒等式](lean/Proofs/Matrix.lean) |

比較した論文・表の版は各記録にある。現在の世界順位と最小性は未確定。

## 応用と再発見

**混合二階微分を行列積9回から7回へ。** [超双対数の行列積](automatic-differentiation/hyper-dual/)に既知の分解を適用した。同じBLASで通常入力を測ると、1,024角では49.032 → 41.647 ms、128角では0.201 → 0.414 ms。入力によっては精度基準も満たさない。

[7積が最小である証明](lean/Proofs/Optimal.lean) · [JAX・PyTorchとの比較](automatic-differentiation/hyper-dual/measurements.md) · [丸め誤差の反例](automatic-differentiation/hyper-dual/stability.md)

| 分野 | 関連する記録 |
|---|---|
| 自動微分 | [一次入力なら5積](automatic-differentiation/affine-hyper-dual/) · [3方向の混合微分を16積で](automatic-differentiation/triple-dual/) |
| 行列積 | [3次多項式の積とテイラー係数](matrix-multiplication/cubic-polynomial/) · [多重複素数の再帰分解](matrix-multiplication/multicomplex/) |
| 信号処理 | [4タップのフィルタと混合微分](convolution/four-tap/) · [FFTで8点Walshの中間値を再利用](fft/partial-walsh/) |
| 双線形計算 | [二次代数の平方で分母の制限が効く例](bilinear-complexity/dyadic-square/) |

## 検証と追加

Python 3.10 以降の標準ライブラリで、各記録の検査をまとめて実行できる。

```sh
python3 -B check.py
```

[Lean 4 の実行手順と未完の証明](lean/README.md) · [ベンチマークと生データ](benchmarks/) · [新しい記録のひな型](TEMPLATE.md)

記録は `分野/短い題名/README.md` に置き、分野の目次とこのページからリンクする。新規性の判断が変わったら、根拠と日付を[調査記録](NOVELTY.md)に追記する。
