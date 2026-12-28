# Source schedules

Arithmetic programs in this directory use numerical factor data from Andrew
Perminov's [FastMatrixMultiplication](https://github.com/dronperminov/FastMatrixMultiplication/tree/441aea55ff2aad364cc2cee7e0d1d77012af6bd6)
catalogue. The source paths and exact formats are recorded in
[sources.tsv](sources.tsv). Entries under `known/stapleton` credit Joshua
Stapleton. Entries under `known/smrt-fmm-schemes` credit Lane Clark and the
[SMRT collection](https://github.com/lclarko/smrt-fmm-schemes/).
Entries under `known/viftode4` credit viftode4 through the same catalogue.
These experiments modify the orientation and/or gate construction. The
following notices accompany the originating datasets.

Some direct sums in the original extension experiment reuse
numerical factors from [DzialoC’s verified schemes](https://github.com/DzialoC/fmm-schemes/releases/tag/v1.0.0),
specifically the 2×7×8, 2×8×9, 2×8×11, 2×8×15, 2×8×16 and 2×9×16
ternary algorithms. The source archive is verified separately and is
not included here. The new schedules have been synthesized locally.
The release archive contains no license file. Redistribution terms for
the original datasets have not been established.

## FastMatrixMultiplication

MIT License

Copyright (c) 2025 Andrew Perminov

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

## SMRT

MIT License

Copyright (c) 2026 Lane Clark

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


## Matmul-rank-n2m

The programs for 2×3×16, 2×3×17 and 2×3×18 start from binary numerical
certificates by the [matmul-rank-n2m project](https://github.com/Justus42/matmul-rank-n2m/tree/9462b41bf4c34f2a1fffdee74243e9a324503883/erkundung/steigung-fuenf/pappus),
coordinated by Justus Jeserigk. The files `3x2x16-r79-gf2.json`,
`3x2x17-r84-gf2.json` and `3x2x18-r89-gf2.json` are covered by the
project's [Apache License 2.0](LICENSE-pappus). The input files are not
included here. We lifted their coefficients over the integers, changed
bases and repeated-factor coordinates, exchanged dimensions and synthesized
new arithmetic programs.
