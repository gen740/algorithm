# Sources and modifications

Study snapshot 4e7e1ff62, rectangular_challenge. The comparison covers the following sources as reviewed on 28 December 2026. Filtered values in [comparison.tsv](comparison.tsv) are ordered rational upper bounds or stricter coefficient classes. Blank means no entry in this extraction. Previous identifies local results and is excluded from the published comparison.

* [MatMulCatalog](https://github.com/solven-eu/matmulcatalog/blob/master/docs/catalog.json) by Benoit Chatain Lacelle and contributors, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Manifest blob b351f91a14cbc1b6b6f347510d66d9d11ae6b9f4. Reduced to minima by shape, restricted to ordered schemes, joined and filtered.
* [Lille digest](https://github.com/sedoglavic/fmm_digest/blob/master/fmm_sota.json) by A. Sedoglavic, blob f6379959dd2cbf67e818f910c4572162a1702727.
* [A. Perminov](https://github.com/dronperminov/FastMatrixMultiplication/blob/master/docs/ranks.md), blob 7548509303b05089cd8b4d6bcdf2772b7ca7adc3, [DzialoC](https://github.com/DzialoC/fmm-schemes/releases/tag/v1.0.0) and [G. Sidebottom](https://github.com/gsidebottom/mat_mul).

The integer data include locally derived schedules from [Perminov and Lane Clark](../catalogue/sources.tsv), with permutations, normalized factors, sign changes, projections and regrouping. The 4×6×17 plan uses the binary 2×3×17 input from [Justus Jeserigk's project](https://github.com/Justus42/matmul-rank-n2m/tree/9462b41bf4c34f2a1fffdee74243e9a324503883), lifted to integers and composed here. Keep the [MIT notices](../catalogue/NOTICE.md) and [Apache 2.0 license](../catalogue/LICENSE-pappus) with these files.

The external rational children are the Dumas–Pernet–Sedoglavic 4×4×4 and 3×4×7, AlphaEvolve 2×4×5 and Smirnov 3×3×6 schemes as archived by [MatMulCatalog schemes](https://github.com/solven-eu/matmulcatalog_schemes). [Exact paths and hashes](children.tsv). They remain under upstream terms. No original third-party rational tables or expansions of those tables are bundled.
