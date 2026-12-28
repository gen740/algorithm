# Identifying 30 bits with 15 fixed Hamming distances

[15 queries](queries/ask-30-15.json) · [Component tables](queries/lifts.json) · [Check](check_hamming.py)

For an unknown binary vector x, use a row of signs s to ask for its distance to the bit string with ones at the negative positions. Subtract the number of negative signs from the answer to get the dot product s·x. Only the auxiliary matrices permit zeros.

Split the vector into 13 and 17 bits. In the first eight rows, the first block encodes 13 bits. Repeat the first seven left rows in the last seven queries. Subtracting each pair cancels the left block and gives twice a row of a ternary 7-by-17 matrix on the right. Its 131,072 answer vectors are distinct. Recover those bits, subtract their contributions and decode the 13 left bits from 8,192 distinct responses. No later question depends on an answer.

Run `python3 -BS check_hamming.py`. The checker enumerates the leaves and verifies the composition identities, including two distinct 7-by-17 witnesses from the [search log](queries/probe_runs.json). It does not enumerate a billion 30-bit inputs.

## Comparison

[Lu and Ye, Table 4](https://arxiv.org/pdf/2012.00396#page=13) list 16 for dimension 30. The [capacity table](queries/capacity.tsv) compares closure under three composition rules using the dimensions of the earlier seeds and then adding the 7-by-17 seed. For 15, 27, 28, 29, 30 and 31 queries the bit capacities change from 29, 63, 67, 69, 73 and 76 to 30, 64, 68, 71, 74 and 77 respectively. These are related consequences of one seed. Earlier seed capacities are inputs to the comparison. Neither optimality nor priority is claimed.

The compositions and previous component sizes follow [Cohen, including Theorem 6.2](https://arxiv.org/pdf/2612.39091#page=20). The auxiliary t6 matrix in the tables comes from that theorem. No ownership of the prior construction is claimed. The search removed one row at a time and scored replacements by the collisions they resolve.
