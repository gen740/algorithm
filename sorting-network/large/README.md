# 112〜524,288入力の20回路をどう検証したか

[全25回路の案内](../README.md) · [検証プログラム](check.py) · [12月24日版の再検査結果](dec24.json) · [12月26日版の再検査結果](dec26.json)

**同じ段数を維持できるかで、採用する回路は変わる。** 例えば761入力で59段以内なら16,046比較器、62段まで使えるなら16,045比較器。192入力は比較器を増やさずに3段短くした。

## 入力数ごとの比較

比較元はすべて [Akiba 2026 v1 表1](https://hexagonmath.org/pdf/2612.05751v1#page=2) の **This work** 列。左から「比較器数 / 段数」の順。削減数は正が改善、段数差は負が改善。各結果から固定版の回路を開ける。

| 入力数 | 比較元 | 今回の回路 | 比較器の削減数 | 段数差 |
|---:|---:|---:|---:|---:|
| 112 | 1,197 / 31 | [1,193 / 31](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_112_1193_31.u32le.xz) | 4 | +0 |
| 192 | 2,527 / 40 | [2,527 / 37](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_192_2527_37.u32le.xz) | 0 | -3 |
| 200 | 2,698 / 40 | [2,696 / 39](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_200_2696_39.u32le.xz) | 2 | -1 |
| 208 | 2,820 / 42 | [2,815 / 40](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_208_2815_40.u32le.xz) | 5 | -2 |
| 240 | 3,379 / 42 | [3,375 / 40](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_240_3375_40.u32le.xz) | 4 | -2 |
| 761 | 16,052 / 60 | [16,045 / 62](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_761_16045_62.u32le.xz) | 7 | +2 |
| 761 | 16,052 / 60 | [16,046 / 59](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_761_16046_59.u32le.xz) | 6 | -1 |
| 768 | 16,163 / 60 | [16,161 / 62](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_768_16161_62.u32le.xz) | 2 | +2 |
| 1,024 | 23,035 / 61 | [23,031 / 57](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_1024_23031_57.u32le.xz) | 4 | -4 |
| 1,536 | 39,653 / 73 | [39,639 / 75](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_1536_39639_75.u32le.xz) | 14 | +2 |
| 1,536 | 39,653 / 73 | [39,651 / 69](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_1536_39651_69.u32le.xz) | 2 | -4 |
| 2,048 | 55,917 / 75 | [55,911 / 72](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_2048_55911_72.u32le.xz) | 6 | -3 |
| 3,072 | 95,171 / 91 | [95,145 / 91](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_3072_95145_91.u32le.xz) | 26 | +0 |
| 3,072 | 95,171 / 91 | [95,153 / 86](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_3072_95153_86.u32le.xz) | 18 | -5 |
| 4,096 | 133,119 / 90 | [133,099 / 83](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_4096_133099_83.u32le.xz) | 20 | -7 |
| 16,384 | 731,731 / 119 | [731,727 / 119](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_16384_731727_119.u32le.xz) | 4 | +0 |
| 32,768 | 1,683,915 / 138 | [1,683,911 / 136](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_32768_1683911_136.u32le.xz) | 4 | -2 |
| 131,072 | 8,715,151 / 165 | [8,715,143 / 165](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/circuits/Sort_131072_8715143_165.u32le.xz) | 8 | +0 |
| 262,144 | 19,616,373 / 193 | [19,615,339 / 190](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_262144_19615339_190.u32le.xz) | 1,034 | -3 |
| 524,288 | 43,850,475 / 215 | [43,848,909 / 212](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/circuits/Sort_524288_43848909_212.u32le.xz) | 1,566 | -3 |

761・768・1,536入力に各1例、比較器を減らすために段数が増えるものがある。表の17入力幅のうち768入力では、この比較元を両指標で同時に上回るか一方を維持する回路を得ていない。3,072入力では91段版から8比較器を追加すると5段短くなる。

## 変更した箇所とその効果

- **192入力**では12×16の格子の両端を組み直した。各端で34本に閉じた78比較器を別の78比較器に替え、各側39,773ケースを検査した。従来の [SortForge](https://github.com/sortforge/sortforge/blob/ee56ffc54d3c01e831dd446a7a3c6887c7933ec9/records/sorting/README.md) も37段で、比較器数は2,529個。今回の利点は37段と2,527個を両立したこと。[配線の組み直し](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/depth.py)
- **1,024入力**では左右それぞれの37本の末端で102個を100個にした。さらに個数を変えない交換も使い、依存経路を短くした。各側90,870ケースを検査した。[Young Merge の57段版](https://github.com/Syed-ghaffar/young-merge/blob/49c62d67e1736aeb998a0eb6917d4d989a1a2550/sorting/README.md) は23,037個。今回の57段版はそこから6個、表の61段版から4個少ない。
- **4,096入力**では [12月24日版の分解](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/PROOF.md#4096-inputs) が133,111個・86段。2,048入力の合流部を2回使い、末端の各33本で81個を79個にした版が133,099個・83段。直前の版から12個、表1から20個減った。
- **262,144と524,288入力**では256列に同じ回路を反復した。[12月24日の改訂版](https://github.com/gen740/sort/tree/5008daf8b9f3458ebbc4ce3ef3a9305645a21dd2/networks) からの追加削減は、前者で1,024入力の4個 × 256列、後者で2,048入力の6個 × 256列。後者を例にとると、論文の43,850,475個から前版までの30個と、今回の1,536個を合わせて1,566個減った。これらの改善には同じ部品の再利用が含まれる。[列を展開するコード](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/large.py)

## 巨大な回路で全入力を扱える理由

1. **格子にする。** 各列を整列してから各行を整列する。上の行は下の行以上にゼロが多いため、行を整列しても列の順序は保たれる。残りの入力は左上からゼロが詰まった階段形に限られる。小さな整列部品は逆転の不可能性を示すLRAT証明などで検査する。
2. **端だけを交換できる条件を調べる。** 正しい回路の末尾に、先頭の w 本だけに作用する部分を切り出す。途中で順序を入れ替えてよいのは互いに線を共有しない比較器だけ。ゼロが w 個以上なら、その部分の出力は全てゼロ。内部でゼロの総数は変わらないから入口も全てゼロで、どんな比較交換をしても変化しない。残るゼロが w 個未満の階段形を全列挙し、反対側も反転とビットの補数で検査できる。例えば4,096入力の今回の末端では各側41,365ケースを調べた。
3. **再帰で組み合わせる。** 大型の合流部は小さな格子と周期的な比較列に分解する。ここでは [Akiba §3–5、特に補題5.1](https://hexagonmath.org/pdf/2612.05751v1#page=10) の数学的議論を用いる。検査コードが確認するのは有限の場合分け、部品、配置、結合、最終的な比較器列。[数学的な前提とコードの対応](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/PROOF.md)
4. **配布物まで照合する。** 復元した比較器を順に読み、各入力線の利用可能段を更新する。比較器数・最長依存経路に加えて、配布したXZを展開した全バイトを照合する。最大の回路は43,848,909組 × 8バイトで350,791,272バイトになる。

## 再現手順

このディレクトリで実行する。最初のコマンドで検査するのは同梱の報告と表の整合性まで。全20回路の再検証には以下の公開版も使う。専用のチェックアウトで、固定した版のPythonスクリプトを実行する。

```sh
python3 -E -B -S check.py
git clone https://github.com/gen740/sort.git sort-public
git -C sort-public checkout --detach e4dcf9d383fa8b8c2617cef35877a8901678762f
python3 -E -B -S check.py --replay sort-public
```

全件の再検証では [5回路の検査器](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/verify.py) と [15回路の検査器](https://github.com/gen740/sort/blob/e4dcf9d383fa8b8c2617cef35877a8901678762f/networks/updates/2026-12-26/compositional/certify.py) を実行し、再生成した検査件数、サイズ、段数、展開後のSHA-256等を含む報告全体の一致を要求する。合成証明の数学的前提までLeanで形式化する作業は残っている。
