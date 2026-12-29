"""Regenerate Table 7 from fixed-plan forward medians."""
import csv
from pathlib import Path

here = Path(__file__).resolve().parent
with (here.parent / "codelet16/fixed.csv").open() as data:
    times = {(r["cpu"], int(r["n"]), r["plan"]): float(r["ns"])
             for r in csv.DictReader(data) if r["sign"] == "-1" and r["samples"] == "16"}

rows = []
for cpu, name in [("turin", "Turin"), ("granite", "Granite Rapids")]:
    if rows:
        rows.append(r"\midrule")
    for n in (256, 512, 1024):
        plans = ["4", "8", "16", "T"] + (["TN"] if n == 256 else [])
        values = [times[cpu, n, plan] for plan in plans]
        cells = [name if n == 256 else "", f"{n:,}"]
        for value in values:
            num = f"{value:,.1f}"
            cells.append(r"\textbf{" + num + "}" if value == min(values) else num)
        if n != 256:
            cells.append("---")
        rows.append(" & ".join(cells) + r"\\")
(here / "codelet-data.tex").write_text("\\newcommand{\\CodeletRows}{%\n" + "\n".join(rows) + "%\n}\n")
