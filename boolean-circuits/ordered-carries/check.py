"""Rebuild the archived non-XOR constructions and check every output by ROBDDs."""

import argparse
import csv
import json
from io import StringIO

from generate import REF, ROOT, majority, price, sorter
from verify import check, require


def generate():
    examples = []
    rows = []
    for n, r in REF.items():
        m = n.bit_length()
        p = n.bit_count()
        v = (n & -n).bit_length() - 1
        old = 7 * n - 3 * m - 7 * p - 3 * v + 3
        ordered = old - 2 * (m - p - int(p == 1))
        data = {"n": n, "ref_maj": r["majority_u2"], "ref_sort": r["sort_u2"]}
        controls = {
            "carry": majority(n, preserve=False, compare=False),
            "ordered": majority(n, compare=False),
            "median": majority(n, preserve=False),
            "triples": majority(n, four=False),
            "maj": majority(n),
            "binary": sorter(n, False),
            "sort": sorter(n),
        }
        known = {}
        for k, (circuit, recipe) in controls.items():
            family = "sort" if k in ("binary", "sort") else "majority"
            code = (family, json.dumps(circuit))
            if code not in known:
                known[code] = check(circuit, family, n)
            size, depth, nodes = known[code]
            require((size, depth) == price(circuit), "bad counters")
            data[k] = size
            if k in ("maj", "sort"):
                data[k + "_depth"] = depth
                data[k + "_recipe"] = recipe
                examples.append(
                    {
                        "family": family,
                        "n": n,
                        "size": size,
                        "depth": depth,
                        "nodes": nodes,
                        "circuit": circuit,
                    }
                )
        require(data["carry"] == old and data["ordered"] == ordered, "MAJ induction")
        require(
            data["binary"] == 9 * n - 5 * m - 4 * p - 2 * int(n >> (m - 2) == 2), "SORT induction"
        )
        rows.append(data)
    return examples, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    require(list(REF) == list(range(2, 64)), "wrong set of comparison widths")
    examples, rows = generate()
    text = StringIO()
    csvw = csv.DictWriter(text, fieldnames=list(rows[0]), lineterminator="\n")
    csvw.writeheader()
    csvw.writerows(rows)
    lines = [json.dumps(row, separators=(",", ":")) for row in examples]
    for name, body in (
        ("bounds.csv", text.getvalue()),
        ("circuits.json", "[\n" + ",\n".join(lines) + "\n]\n"),
    ):
        path = ROOT / name
        if args.write:
            path.write_text(body)
        else:
            require(path.read_text() == body, f"changed: {name}")
    print("Verified", len(examples), "circuits and all controls")
    extra = [min(r["ref_maj"], r["median"]) - r["maj"] for r in rows]
    new = sum(r["maj"] < r["ref_maj"] <= r["median"] for r in rows)
    print("MAJ vs better of table and median:", sum(extra), "saved across",
          sum(d > 0 for d in extra), "widths,", new, "new widths below table")
    for a, b in [
        ("ref_maj", "median"),
        ("ref_maj", "triples"),
        ("ref_maj", "maj"),
        ("triples", "maj"),
        ("ref_sort", "sort"),
    ]:
        diff = [r[a] - r[b] for r in rows]
        print(
            a,
            b,
            "better/equal/worse",
            sum(x > 0 for x in diff),
            diff.count(0),
            sum(x < 0 for x in diff),
            "net saving", sum(diff),
            "max saving",
            max(diff),
        )


if __name__ == "__main__":
    main()
