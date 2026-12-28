# CPU での二重前向き微分

2026-12-28。macOS 27.3 arm64、Python 3.13.18、NumPy 2.5.5、JAX / jaxlib 0.12.2、PyTorch 2.16.0、HIPS Autograd 1.9.1。全て CPU・float64。比較対象は密行列積1個に対する前向き微分2回。全8入力に値があり、混合成分への入力も非零とする。入力が一次までしかない場合、ゼロ項を落とした比較が別途必要になる。

## 通常設定での経過時間

単位は ms。各条件3組の入力、各5回、合計15回の中央値。失格は4つの出力のいずれかで、行の上半分または下半分の最大絶対差が、標準9積の対応範囲の最大絶対値の $10^{-10}$ 倍を超えた場合。時間は生データに残す。標準9積は丸めを含むため、[小規模な厳密検算](stability.md)も別に実施した。

| 一辺・入力 | JAX JIT | PyTorch | Autograd | 同一BLAS 9積 | 7積 | 分割判定付き7積 |
|---|---:|---:|---:|---:|---:|---:|
| 128 通常 | 1.326 | 0.735 | 0.420 | **0.201** | 0.414 | 0.556 |
| 512 通常 | 13.113 | 7.225 | 7.022 | 6.712 | **6.554** | 8.602 |
| 1024 通常 | 95.209 | 52.865 | 52.163 | 49.032 | **41.647** | 44.933 |
| 1024 微小 | 91.006 | 48.098 | 46.535 | 45.450 | **39.349** | 44.145 |
| 1024 行 | 89.789 | 53.178 | 50.621 | **47.185** | 失格 | 55.032 |
| 1024 内積 | 77.918 | 51.743 | 48.776 | **47.646** | 失格 | 57.056 |

通常は独立標準正規分布。微小は $X$ と $XY$ 成分を左右とも $2^{-70}$ 倍。行と内積はそれぞれ途中で倍率が変わるように作ったストレス試験。[生成コード](benchmark.py)の inputs を参照。分割判定付きでは通常と微小で分割なし、行と内積で2ブロック。内積の最大差の比は一括で約54、分割後は $3.8×10^{-15}$ になった。

通常の1024で同じ入力・反復番号の15対を比較すると、7積は標準9積に15勝、PyTorchに13勝、JAXに15勝。異なる入力は3組で、15個の独立な問題ではない。マシンは共有中で負荷が変化する。CPU時間と経過時間の比の中央値は同じ行の7積で1.42、JAXで6.75。各ライブラリの並列化の違いが含まれる。

## 同じバックエンドでの対照

JAX は両方式で JIT を使い、PyTorch は両方式で eager を使った。標準は各ライブラリの matmul に jvp を二重適用し、7積は同じライブラリの演算のみで正規化・7積・復元を行う。通常の1024の中央値を示す。

| バックエンド | 初回 標準 → 7積 | 別の3入力 標準 → 7積 |
|---|---:|---:|
| JAX | 95.209 → 74.637 | 84.046 → 76.307 |
| PyTorch | 52.865 → 51.870 | 47.284 → 44.763 |
| Accelerate 直接呼び出し | 49.032 → 41.647 | 44.184 → 40.024 |

初回の PyTorch 内では7積が15対中8勝。微小入力では標準48.098に対して7積57.810で逆転する。高速化は入力や実装に依存する。
初回と制限設定の後に centered オプションを実装した。追加測定では復元順序を変えた centered 版も通常42.110、内積54.954だった。
制限設定では通常の1024で直接呼び出す7積が91.553、PyTorch が104.778、JAX が75.483。JAXのCPU時間と経過時間の比が8.06であり、制限設定を単一スレッド同士の比較とは呼べない。

各条件の最初の入力で PyTorch のディスパッチ記録と JAX の最適化後 HLO に標準9個・7積版7個の行列積を確認した。HLO は静的な dot の数で、ハードウェア命令数ではない。同じBLASの対照は前処理の差も含む。実装から独立した数式による削減は[演算数の証明](proof.md)を参照。

## 再現

実行順は反復ごとにシャッフル。各方式の入力を事前に用意し、JITコンパイル・監査・正しさの照合とウォームアップの後に測る。倍率選択、分割判定、必要なコピー、出力の復元と確保、JAX の完了待ちを含む。フレームワークへの入力の受け渡しと出力の NumPy への変換は時間外。勾配テープをさらに微分する費用、GPU、PyTorch のコンパイルモードは未測定。

```sh
python3 -m pip install -r requirements-bench.txt
export JAX_PLATFORMS=cpu JAX_ENABLE_X64=true
unset VECLIB_MAXIMUM_THREADS OPENBLAS_NUM_THREADS OMP_NUM_THREADS XLA_FLAGS
python3 benchmark.py --output run.csv
python3 benchmark.py --methods torch jax autograd centered --seeds 809 919 1019 --cases 1024:normal 1024:inner --output repeat.csv
VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 XLA_FLAGS=--xla_cpu_multi_thread_eigen=false python3 benchmark.py --output limited.csv
python3 benchmark.py --summary results/default.csv
```

| 条件 | 全試行 | 環境・演算監査 |
|---|---|---|
| 通常設定 | [CSV](results/default.csv) | [JSON](results/default.json) |
| 制限設定 | [CSV](results/limited.csv) | [JSON](results/limited.json) |
| 別の3入力 | [CSV](results/repeat.csv) | [JSON](results/repeat.json) |
