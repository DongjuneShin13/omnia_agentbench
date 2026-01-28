import csv, re

# 변환할 입력/출력 파일 설정
# 현재 dev용 입력 CSV: /Users/hjuh/Desktop/omnia/freebase_dev_triples.csv
# 출력 NT 파일은 현재 디렉터리(omnia_agentbench) 아래에 생성
in_csv = "../freebase_dev_triples.csv"
out_nt = "freebase_dev_triples.nt"

lang_pat = re.compile(r"^(.*)@([a-zA-Z-]+)$")

def esc(s: str) -> str:
    return s.replace("\\", "\\\\").replace('"', '\\"')

def to_uri(s: str) -> str:
    """Freebase ID나 네임스페이스를 URI로 변환"""
    s = s.strip()
    # 이미 URI 형식이면 그대로 반환
    if s.startswith("<") and s.endswith(">"):
        return s
    # Freebase URI로 변환
    # /wikipedia/... 같은 경우 / 제거
    if s.startswith("/"):
        s = s[1:]
    return f"<http://rdf.freebase.com/ns/{s}>"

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

        # subject와 predicate를 URI로 변환
        s_uri = to_uri(s)
        p_uri = to_uri(p)
        
        # object 처리: Freebase ID나 경로 형식이면 URI로, 그 외는 literal로
        if o.startswith("/") or o.startswith("m.") or ("." in o and not o.startswith("<") and not o.startswith('"')):
            # Freebase ID나 네임스페이스 형식으로 보이면 URI로 변환
            o_formatted = to_uri(o)
        else:
            # 그 외는 기존 함수로 처리 (literal 또는 이미 URI 형식)
            o_formatted = to_obj(o)

        f_out.write(f"{s_uri} {p_uri} {o_formatted} .\n")
        written += 1

print(f"wrote: {out_nt}")
print(f"written triples: {written}")
print(f"skipped rows: {skipped}")
