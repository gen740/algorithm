# 先行研究と今回の差分

[結果と条件](README.md) · [置換の合成](permutations.md) · [XOR](../../convolution/punctured-xor/README.md) · [反周期](../../convolution/wrap-three/README.md)

2026-12-28 の調査。**世界初と確認できた数学的結果はない。** 同じ数値が論文に載っているかに加え、既存の定理に代入すれば直ちに得られるか、既知の構成でより少ない積が得られるかを調べた。証明の形式化と探索の自動化にはそれぞれ別の評価が必要になる。

## 何が既知で、何を追加で調べるべきか

| 主張 | 最も近い既報・導出 | この記録の位置づけ |
|---|---|---|
| 低い階数の行列から独立なものを選ぶ | [Nakatsukasa・Soma・Uschmajew, `2, Algorithm 1 と Theorem 2](https://arxiv.org/pdf/1503.08601#page=7) | 貪欲法の原理は既知。ここでは小さな整数ベクトルだけを調べた。全空間での最小階数和は保証しない |
| 3要素の置換を9積で合成 | [Pospelov, Theorem 7(1)](https://arxiv.org/pdf/1003.4679#page=9) と [Alder–Strassen 下限の記述](https://ir.cwi.nl/pub/25695/LALG8327.pdf#page=9) | 既約表現の次数が1,1,2なので複素数上で 1+1+7。上限が有理数でも実現することを示した。最小値は既知 |
| 4枚の階数2の行列から2×2行列積を取り出す | [Ye・Lim の構造化行列とテンソルの対応](https://arxiv.org/abs/1601.00292)と上記の基底探索 | 既知の問題を別の代数の積へ移す枠組みがある。今回の因子共有と4枚目の閉じ方を同じ手順で判定する文献は未特定。これだけで汎用の認識アルゴリズムの新規性は言えない |
| 和集合、交差、約数で分類する積 | [Björklund ほか、式15以降の covering product](https://arxiv.org/pdf/cs/0611101#page=6) · [半モジュラー束などの高速Möbius反転](https://arxiv.org/abs/1603.03889) | 順序に沿って和を取り成分積を戻す構成で説明できる。演算総数や任意の打ち切りでの最適性を一括して主張しない |
| 非零の1点を除く XOR 畳み込み | [Strassen の交換条件、Landsberg・Michałek `2.1](https://arxiv.org/pdf/1504.03732#page=4) と Walsh 変換 | 任意次元の同じ記述は未確認だが、既知の下限とゼロ埋めから直ちに導出可能。詳細は下記 |
| 部分集合族での除算なしの区間積と例外の補正 | [XOR と Karatsuba 型分割の解説](https://qiita.com/Suu0313/items/ccc7a7ccd94a3814b36d) · 上記の包除・被覆積 | 完全な立方体では3積分割を各座標に適用できる。集合族外に出た和集合だけを補正する問題設定が照合候補。6件の上限のみ |
| 3点の反周期畳み込みで4積 | [Winograd 型の多項式剰余による方法](https://encyclopediaofmath.org/wiki/Winograd_small_convolution_algorithm) · [Ye・Lim `8](https://arxiv.org/pdf/1601.00292#page=20) | 符号を変えれば巡回畳み込み。後者は構造の対応であり、係数体や次数を取り違えない。4積は既知の原理で説明できる |
| 整数倍率 D について、3が D を割るときだけ4積、ほかは5積 | [Winograd の複雑性定理の解説](https://eng.libretexts.org/Bookshelves/Electrical_Engineering/Signal_Processing_and_Modeling/Fast_Fourier_Transforms_%28Burrus%29/06%3A_Winograd%27s_Short_DFT_Algorithms/6.04%3A_Winograd%27s_Complexity_Theorems) · [有限体上の双線形下限に関する2026年の研究](https://arxiv.org/abs/2603.07280) | 非零整数倍率を全て量化した同じ記述は未確認。既存の体上の下限の組合せと小さい整数構成から導出できる。後者は下限の一般的背景で、この式の出典ではない |

## 既存定理を当てはめるとどうなるか

**置換の積。** Pospelov の定理は代数閉体で標数が群の位数を割らない場合を扱う。複素数上の $S_3$ では3次元以上の既約表現がなく、定理の $T_3=0$ に該当する。1次元が2個、2次元が1個なのでランクは9。有理数上では三つの座標を置換する表現の和ゼロ部分が有理数で定義され、残りは自明表現と符号表現。既報の9という値を改良したとは言えない。新たに検証したのは、具体的な探索座標での9積と、既約表現の分類を前提にしない8積排除である。

**XOR。** 単位元に対応するスライスは恒等行列。出力数 m と同数の積で足りれば、Strassen の交換条件から任意の二つのスライスの交換子の階数は0。欠けた点 p を作る二つの添字 a, b の左乗算は $e_a$ に作用させるだけで可換でないことが分かる。従って少なくとも m+1 積。ゼロを補うと m+1 積で十分。Leanではこの特殊な条件に必要な等式を直接証明している。

**反周期。** 有理数上で $x^3+1=(x+1)(x^2-x+1)$。一次成分に1積、二次成分に3積で足りる。法3では $(x+1)^3$ に変わり、3次元の局所代数になる。すると下限は $2\times3-1=5$ になる。この差から倍率の必要条件が分かる。整数上での十分性には別途、3倍を4積で返す式と1倍を5積で返す式が必要で、[両方を掲載した](../../convolution/wrap-three/README.md)。任意の係数体で同じ積数とは言わない。

**基底探索。** 文献の問題は行列空間内の基底そのものを低階数にすること。今回の3軸での探索は有限の辞書から係数ベクトルの基底を選んでいる。係数から行列への写像が単射でない場合には階数0の候補もある。複数出力での積の共有を許したときの最小積数は基底ごとの階数和を下回り得る。272番の10積と9積の差が実例である。

## 調査範囲

論文タイトルと要旨、arXivの本文検索、公開された論文の該当定理、関連する解説と引用を調べた。検索語は low-rank basis in a matrix subspace、tensor CP decomposition、group algebra minimal rank、matrix multiplication tensor recognition、Strassen commutativity equations、punctured Walsh transform、XOR convolution without division、intersection and covering convolution、skew circulant、cyclic convolution length three、integer bilinear complexity など。分野により同じ写像が群環、巡回行列、信号処理、有限集合の演算として現れるので名称を変えて比較した。

89件は手元の保存結果からの改善数。全89問について世界最良の上限を網羅した調査ではない。購読制限のある全文、索引されない実装、別の座標系で記載された同値な結果、Leanによる別証明の初出は未確認。
