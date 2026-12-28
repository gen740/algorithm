# Selecting six of fourteen in 33 comparisons

[Network](Select_14_6_33_16.json) · [Exhaustive check](check.py)

For each zero-based pair (i,j) in order, place the smaller key on i and the larger on j. Return wires 8 through 13. They hold the largest six keys as a multiset, in no specified order. Scheduling each comparator immediately after its latest input gives depth 16.

Run `python3 -BS check.py` to verify all 16,384 binary inputs. For any ordered input, thresholding commutes with min and max. If a discarded key were strictly greater than a selected one, thresholding at the discarded key would leave a discarded one and a selected zero. The check rules this out. Ties require no stability.

[Oliveira, Table 1](https://arxiv.org/pdf/2612.27521#page=8) gives 32–34 for this specification. The witness reduces that interval to 32–33 using the cited lower bound. A beam search grew the network on inputs of critical weight, then the verifier checked all weights. The search improved one of seven development specifications. Optimality and priority remain open.
