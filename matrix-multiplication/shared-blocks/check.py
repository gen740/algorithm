"""Check the distributed integer circuits and the factored rational certificates."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
import gzip
import json
from math import gcd, lcm
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

from certify import HERE, check, read, require


def rows(name):
    with (HERE / name).open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def dims(text):
    return tuple(map(int, text.split("x")))


def child_table(item, cache, fetch):
    """Convert archived dense trace factors to the checker's integer convention."""
    path = cache / item["name"]
    if not path.exists() and fetch:
        with urlopen(item["url"], timeout=45) as stream:
            raw = stream.read(8 * 1024 * 1024)
    else:
        raw = path.read_bytes()
    child = json.loads(raw)
    normalized = json.dumps(child, sort_keys=True, separators=(",", ":")).encode()
    require(sha256(normalized).hexdigest() == item["sha256"], "source hash")
    if not path.exists() and fetch:
        cache.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as out:
            out.write(raw)
    terms = []
    denominator = 1
    for triple in zip(*(child[k] for k in "uvw"), strict=True):
        factors = []
        scale = 1
        for row in triple:
            values = list(map(Fraction, row))
            d = lcm(*(v.denominator for v in values))
            factors.append([[j, int(d*v)] for j, v in enumerate(values) if v])
            scale *= d
        denominator = lcm(denominator, scale)
        terms.append((factors, scale))
    for factors, scale in terms:
        for entry in factors[2]:
            entry[1] *= denominator // scale
    return dict(n=child["n"], denominator=denominator, rank=len(terms),
                terms=[f for f, _ in terms])


def direction(sparse):
    g = gcd(*(v for _, v in sparse))
    if sparse[0][1] < 0:
        g = -g
    return [(i, x//g) for i, x in sparse]


def run(cache, fetch, temp):
    blocks = {}
    for path in (HERE / "blocks").glob("*.json"):
        info = check(path)
        blocks[dims(info["shape"])] = info["rank"]
    for item in rows("children.tsv"):
        if item["name"] == "child13.json":  # used only to derive a stored parent
            continue
        path = temp / item["name"]
        path.write_text(json.dumps(child_table(item, cache, fetch)))
        info = check(path)
        blocks[dims(info["shape"])] = info["rank"]
    parents = {}
    for path in (HERE / "parents").glob("*.json"):
        check(path)
        parents[path.stem] = read(path)
    recipes = json.loads((HERE / "recipes.json").read_text())
    comparison = {r["shape"]: r for r in rows("comparison.tsv")}
    seen = set()
    for r in rows("records.tsv"):
        shape, regime = r["shape"], r["regime"]
        rank = int(r["rank"])
        baseline = min(int(v) for k, v in comparison[shape].items()
                       if k not in ("shape", "previous") and v)
        require(rank < int(r["before"]) <= baseline == int(r["public"]), shape)
        require((shape, regime) not in seen, "duplicate")
        seen.add((shape, regime))
        if regime == "Z":
            raw = gzip.decompress((HERE / "integer" / (shape + ".json.gz")).read_bytes())
            require(sha256(raw).hexdigest() == r["sha256"], shape)
            path = temp / "integer.json"
            path.write_bytes(raw)
            info = check(path)
            require(info["denominator"] == 1 and all(str(v) == r[k] for k, v in info.items()), shape)
        else:
            require(regime == "Q", regime)
            parent, groups = recipes[shape]
            (m, k, n), terms, _ = parents[parent]
            a, b = dims(r["client"])
            require(parent == r["parent"] and (m,k,n) == dims(r["base"]), shape)
            require(sorted((m*a,k*b,n)) == list(dims(shape)), shape)
            require(sorted(i for g in groups for i in g) == list(range(len(terms))), shape)
            cost = 0
            for g in groups:
                require(g and all(direction(terms[j][0]) == direction(terms[g[0]][0])
                                  for j in g), "different left forms")
                cost += blocks[tuple(sorted((a,b,len(g))))]
            require(cost == rank, shape)
        print(shape, regime, rank)
    require(len(seen) == 44 and len({k for k, _ in seen}) == 42, "coverage")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("cache", type=Path, help="directory containing child4.json through child7.json")
    parser.add_argument("--fetch", action="store_true", help="download missing public child tables")
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        run(args.cache, args.fetch, Path(folder))
