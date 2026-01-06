import csv, re

in_csv = "freebase_sample_head_10M.csv"
out_nt = "freebase_sample_head_10M.nt"

lang_pat = re.compile(r"^(.*)@([a-zA-Z-]+)$")

def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')

def to_obj(o: str) -> str:
    o = o.strip()
    if o.startswith("<") and o.endswith(">"):
        return o
    m = lang_pat.match(o)
    if m:
        lit, lang = m.group(1), m.group(2)
        return f"\"{esc(lit)}\"@{lang}"
    if o in ("true", "false"):
        return f"\"{o}\"^^<http://www.w3.org/2001/XMLSchema#boolean>"
    try:
        int(o)
        return f"\"{o}\"^^<http://www.w3.org/2001/XMLSchema#integer>"
    except:
        pass
    try:
        float(o)
        return f"\"{o}\"^^<http://www.w3.org/2001/XMLSchema#double>"
    except:
        pass
    return f"\"{esc(o)}\""

with open(in_csv, newline="", encoding="utf-8") as f_in, \
     open(out_nt, "w", encoding="utf-8") as f_out:

    r = csv.DictReader(f_in)
    skipped = 0
    written = 0

    for row in r:
        s = row.get("subject")
        p = row.get("predicate")
        o = row.get("object")

        if not s or not p or not o:
            skipped += 1
            continue

        s = s.strip()
        p = p.strip()
        o = o.strip()

        if not (s.startswith("<") and p.startswith("<")):
            skipped += 1
            continue

        f_out.write(f"{s} {p} {to_obj(o)} .\n")
        written += 1

print(f"wrote: {out_nt}")
print(f"written triples: {written}")
print(f"skipped rows: {skipped}")
