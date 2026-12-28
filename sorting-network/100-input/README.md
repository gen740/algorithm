# 100個の値を何回の比較で、何段で並べられるか

[全25回路](../README.md) · [平均交換回数を減らす配線](swaps.md) · [検査コード](check.py) · [Leanによる証明範囲](../../lean/README.md)

**比較器を少なくしたいときは1,025個・28段、並列計算の段数を減らしたいときは1,029個・26段。** 例えば一度に100個の値が届く回路を設計するとき、4個の比較器を追加すると最長の依存経路を2段短くできる。実機の時間はここから直接は決まらない。

| 比較した回路 | 比較器数 | 段数 | Akiba 表1からの変化 |
|---|---:|---:|---|
| [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) | 1,035 | 32 | 比較元より前の例 |
| [Akiba 表1](https://hexagonmath.org/pdf/2612.05751v1#page=2)・[元データ](https://github.com/iwiwi/algorithm-proofs/blob/6d4b5eb6c1ba0f9a880652b9c4fa7b3c0e65b14e/02-Smaller-sorting-networks-for-23-input-sizes/networks/small/Sort_100_1031_32.json) | 1,031 | 32 | 基準 |
| [28段版](Sort_100_1025_28.u32le.xz) | **1,025** | 28 | 6個・4段削減 |
| [26段版](Sort_100_1029_26.json) | 1,029 | **26** | 2個・6段削減 |

## 4個追加すると、なぜ2段短くなるのか

![28段版。25入力の列を4本並べ、52本と48本に分けて整列し、最後の97個で合流する](construction.svg)

1. 25個ずつ4列に分け、同時に整列する。28段版の各列は[130個・15段](https://bertdobbelaere.github.io/sorting_networks_extended.html#N25L130D15)、26段版は[131個・13段](https://bertdobbelaere.github.io/sorting_networks.html#N25L131D13)を使う。各列に1個追加するため、合計で4個増える。
2. 各列の1、3、…、25番目を集めた52本を215個、2、4、…、24番目を集めた48本を193個で整列する。
3. 各列で前者に含まれるゼロの個数は、後者と同じか1個多い。4列合計で差は最大4個。この制約を使って最後の97個で合流する。

両版の末尾は **215 + 193 + 97 = 505個**で配線も順序も一致する。全体の段数は、各比較器について2本の線の到着段の大きい方に1を足し、両線を更新して求めた。[公開版の構成コード](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/reproduce.py) · [28段の全配線](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/network.svg)

28段版の構成には、SortForge の[13行の合流部](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/M4_C4_13_150_8.json)と[96入力回路](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/Sort_96_959_28.json)由来の85個の比較器を使った。48本側では12行を4行おきに分け、3行×4列の小さな合流部を4組作った。各組は到着段を条件に加えてSATで選んだ12比較器を使う。合計は行の整列に12 × 5個、小さな合流部に4 × 12個、最後に85個で193個になる。

## 全入力に対して正しいか

| 回路 | 論理変数 | 初期節 | 矛盾までの導出 |
|---|---:|---:|---:|
| 28段 | 2,249 | 6,448 | [50,779](proofs/S100.lrat.gz) |
| 26段 | 2,257 | 6,472 | [50,693](proofs/Sort_100_1029_26.lrat.gz) |

**論理式による検査**　[検査器](../rup.py)が配線から「出力に隣接した逆転がある」という論理式を作り、LRAT証明から矛盾を再現する。さらにLeanで[28段版](../../lean/Proofs/Sort100.lean)と[26段版](../../lean/Proofs/Sort100D26.lean)の両方について配線と逆転の不可能性を検査し、[任意の全順序での整列と入力値の保存](../../lean/Proofs/Order.lean)を証明した。

**独立な列挙**　各列の最初の12個は互いに異なる2本を比較する。比較後の各組は 00、01、11 の3通りで、余る1本は2通り。よって各列で 2 × 3¹² = 1,062,882 通りを全て検査できる。整列した25本はゼロの数だけで決まり、末尾505個の検査は 26⁴ = 456,976 通りで尽くせる。これは[二値化の原理](../README.md#検証の読み方)で任意の値にも通用する。

## なぜ12本の合流に12個の比較器で足りるのか

12本を自由に選ぶと二値入力は4,096通りある。実際には各列が整列済みなので、そこから取る3本は 000、001、011、111 の4通り。どれも元の25本の列を適切な位置で0から1に切り替えれば作れる。4列を独立に選んだ256通りを行ごとに整列すると、**合流部の入口には35通りしか現れない**。

[verify_cells](check.py) では配線から4組の合流部を取り出し、それぞれで35通りを復元した。4,096通り全てを通すと整列できない例があるが、到達する35通りでは失敗がゼロになる。前段が何を保証するかで、後段に必要な機能が変わる例である。

## どこまで削れるか

**最後の97個を丸ごと作り直す場合。** 最初の928個または932個を固定し、番号の小さい線に小さい値を送る比較器を使う。この条件では任意のつなぎ替えを許しても末尾には最低97個必要になる。

- [verify_join](check.py) は、各列のゼロの数を変えて97種類の入力を作り、固定部分まで実行する。
- 先頭の連続したゼロと末尾の連続した1は動かせない。残る区間内で、左側にゼロが不足する境界を一つ選ぶ。整列するにはその境界をまたいでゼロを運ぶ比較器が少なくとも1個要る。
- 各入力について使える線対を全て書き出すと、97集合はどの二つも交わらない。従って97個が下界で、実際の合流部は各集合をちょうど1回ずつ使う。

この下界は前半を変更した回路には適用できない。100入力全体での最小比較器数、最小段数、現在の順位は未確定。

## 再検証

このディレクトリで `python3 -E -B -S check.py` を実行する。両回路の共通部分、段数、LRAT、列挙、97個の下界をまとめて再検査する。[読み込みコード](circuits.py) は28段版をXZ展開後にリトルエンディアンの符号なし32ビット整数対、26段版をJSONの `nw` として読む。回路・図・反例・構造検査の出典は [gen740/sort 固定版](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/README.md)。

<details>
<summary>補足　今の配線から1個だけ取り除けるか</summary>

**一つだけ消す試験。** 0始まりの線95と99だけに1を入れる。最後の比較器 (97, 98) を消すと、どちらの版も出力の線97、98に 1, 0 が残る。検査では全2,054箇所で、その位置専用の入力を使い、元の回路なら整列し、削除した回路で逆転することを確認する。

この試験は整列の証明や97個の下界には使わない。複数個を同時に消したり配線を変更したりする余地は残る。
`python3 -E -B -S check.py --deletions` で [28段版の反例](Sort_100_1025_28.witnesses) と [26段版の反例](Sort_100_1029_26.witnesses) を追加検査できる。

</details>

<details>
<summary>Notices for the reused SorterHunter and SortForge components</summary>

```text
MIT License

Copyright (c) 2017 bertdobbelaere
Copyright (c) 2026 totomanov

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

</details>
