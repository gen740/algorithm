# 4位置のフィルタ出力をまとめて求める

[全分野の一覧](../README.md) · [CPU実測](../benchmarks/README.md)

| 計算 | 直接計算 → 共有後 | 検証範囲 |
|---|---:|---|
| [4タップと7枚の入力](four-tap/README.md) | 16 → 7積 | [多項式の係数表](../matrix-multiplication/cubic-polynomial/README.md)を転用。7積が最小 |
| [同じ計算に2方向の混合微分を追加](four-tap/README.md#フィルタと信号がそれぞれ二方向の一次摂動を持つ場合) | 112 → 35積 | 入力の混合二階成分はゼロ。[5積の微分](../automatic-differentiation/affine-hyper-dual/README.md)を組み合わせた。下界は21積 |

どちらも1タイルの行列積回数。長い系列で隣のタイルを再利用する方法や端の処理は含めていない。
