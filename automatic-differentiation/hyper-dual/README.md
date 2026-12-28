# 超双対数の行列積を9積から7積へ

[微分の方式を選ぶ](../README.md) · [7積の最小性](../../lean/Proofs/Optimal.lean) · [倍率を含む恒等式](../../lean/Proofs/Algebra.lean)

**行列積一つを2方向に微分し、値と3種類の微分を出す。** 直接式の9回を7回にまとめた。両入力が一次までなら、さらに[5回に省ける](../affine-hyper-dual/README.md)。

| CPUでの通常入力・中央値 | 同じBLASの9積 | 7積 | 見方 |
|---|---:|---:|---|
| 128角 | 0.201 ms | 0.414 ms | 加減算や変換を含めると遅い |
| 1,024角 | 49.032 ms | 41.647 ms | 約15%短縮 |

[測定記録](measurements.md)には、入力成分の尺度を変えると7積が精度基準を満たせなかった例もある。微分の値が小さい場合は[反例と対策](stability.md)を先に確認する。

## 何を計算するか

二つの行列の値・2方向の一次微分・混合二階微分を同時に伝播する。各入力を
$a+bX+cY+dXY$ と表す。$X^2=Y^2=0$ なので、滑らかな関数の形式的な展開では
$f(a+X+Y)=f(a)+f'(a)(X+Y)+f''(a)XY$ となる。一般のヘッセ行列全体を一度に計算する手法ではない。

[Yu らの W 状態の分解](https://arxiv.org/pdf/0910.0986#page=2)を、[二次代数の平方](../../bilinear-complexity/dyadic-square/)で $D=0$ とした行列演算に適用した。分解の数学的な原理は既知である。この適用や実装の優先権は未確定。

* [恒等式と演算数の証明](proof.md)　入力の変換と出力の復元を含む。古典的な正方行列積で $18N^3-4N^2$ から $14N^3+23N^2$ へ。指数は3のまま。
* [数値安定性と反例](stability.md)　倍率の選択、内積方向を含む分割、任意精度整数を使う場合の違い。
* [CPU比較と再現手順](measurements.md)　JAX、PyTorch、HIPS Autograd、同一BLASの標準9積。失敗した条件も含む。

## 使い方

Python 3.10 以降と NumPy が必要。このディレクトリから実行する。

```python
import numpy as np
from kernel import seven, adaptive, exact

rng = np.random.default_rng(740)
left = [rng.normal(size=(8, 5)) for _ in range(4)]
right = [rng.normal(size=(5, 9)) for _ in range(4)]
p, dx, dy, dxy = seven(*left, *right)
out = adaptive(*left, *right)
ref = exact(*left, *right)
for x, y in zip(out, ref):
    np.testing.assert_allclose(x, y, atol=1e-12, rtol=1e-12)
```

| 関数 | 用途 | 代償 |
|---|---|---|
| `nine` | 通常の積の微分則、比較用 | 9回の行列積 |
| `seven` | 行列内の桁のばらつきが小さい密行列 | 局所的な桁落ちを見逃す |
| `adaptive` | 行・列・内積軸に沿ってスケールが変わるとき | タイルあたり7回。分割上限を超えると例外 |
| `adaptive(..., centered=True)` | 一次成分の復元前に基準値を引く | 順序変更で救える相殺は一部 |
| `exact` | 有限の float64 入力から出力の丸めまで厳密に検査 | 整数行列7積。大きな整数の計算が高価 |

高速版でゼロに近い成分の相対精度が重要な場合は `exact` で確認する。入力配列は有限な float64 の2次元配列を渡す。macOS では Accelerate を直接呼び、それ以外の環境では NumPy を使う。後者の速度は未測定。

```sh
python3 -B check.py       # 標準ライブラリのみ。基底対と演算数
python3 -B accuracy.py    # NumPy。独立な有理数計算との照合
```

2方向の7積は、[任意方向の最小積数](../mixed-jets/README.md)で両側に混合入力を1個ずつ持つ場合に当たる。
