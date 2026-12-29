"""Append official Korean Lotto 6/45 results; never overwrite verified history."""
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
import json
import os
import sys
import time
from urllib.request import Request, urlopen
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parents[1]
SEED = ROOT / "seed.json"
DATA = ROOT / "lotto-data.json"
SCHEMA = "lotto645-lab-data-v1"
BASE = date(2002, 12, 7)
KST = timezone(timedelta(hours=9))
OFFICIAL = "https://www.dhlottery.co.kr/lt645/selectPstLt645InfoNew.do"
MIRRORS = (
    "https://smok95.github.io/lotto/results/all.json",
    "https://papaya5rhw1984.github.io/lotto-data/all.json",
)

def due_round(now):
    n = (now.date() - BASE).days // 7 + 1
    if now.weekday() == 5 and now.hour < 22:
        n -= 1
    return n

def integer(v):
    if type(v) is int:
        return v
    if isinstance(v, str) and v.isascii() and v.isdigit():
        return int(v)
    raise ValueError(f"invalid integer: {v!r}")

def validate_row(row, n):
    if not isinstance(row, list) or len(row) != 9 or type(row[0]) is not int or row[0] != n:
        raise ValueError(f"회차 {n}: invalid row")
    if row[1] != (BASE + timedelta(weeks=n-1)).isoformat():
        raise ValueError(f"회차 {n}: invalid date")
    nums = row[2:8]
    if any(type(v) is not int or not 1 <= v <= 45 for v in row[2:]) or len(set(row[2:])) != 7 or nums != sorted(nums):
        raise ValueError(f"회차 {n}: invalid numbers/bonus")
    return row

def validate_rows(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("empty/invalid rows")
    for n, row in enumerate(rows, 1):
        validate_row(row, n)
    return rows

def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))

def get_json(url, official=False):
    headers = {"Accept": "application/json", "User-Agent": "LOTTO645LAB/1.2 (weekly public result checker)"}
    if official:
        headers["Referer"] = "https://www.dhlottery.co.kr/lt645/result"
    for attempt in range(3):
        try:
            with urlopen(Request(url, headers=headers), timeout=20) as res:
                content = res.read(2_000_001)
                if len(content) > 2_000_000:
                    raise ValueError("response size limit")
                return json.loads(content)
        except Exception as exc:
            if attempt == 2:
                raise RuntimeError(f"{url}: {exc}") from exc
            time.sleep(3 * (attempt+1))

def normalize_official(item):
    n = integer(item["ltEpsd"])
    d = str(item["ltRflYmd"])
    if len(d)==8 and d.isdigit():
        d = f"{d[:4]}-{d[4:6]}-{d[6:]}"
    nums = sorted(integer(item[f"tm{i}WnNo"]) for i in range(1,7))
    return validate_row([n,d,*nums,integer(item["bnsWnNo"])],n)

def official_round(n, fetch=get_json):
    raw = fetch(OFFICIAL+"?"+urlencode({"srchDir":"center","srchLtEpsd":n}), official=True)
    items = raw["data"]["list"]
    if not isinstance(items, list):
        raise ValueError("official response list missing")
    matches = [normalize_official(x) for x in items if integer(x["ltEpsd"])==n]
    if len(matches)!=1:
        raise ValueError(f"official round {n} missing or duplicate")
    return matches[0]

def load_mirrors(fetch=get_json):
    mirrors = []
    for url in MIRRORS:
        try:
            raw = fetch(url)
            rows = sorted([[integer(x["draw_no"]),str(x["date"])[:10],*sorted(integer(v) for v in x["numbers"]),integer(x["bonus_no"])] for x in raw], key=lambda r:r[0])
            validate_rows(rows)
            mirrors.append((url,rows))
        except Exception as exc:
            print(f"WARNING mirror unavailable/invalid: {url}: {exc}", file=sys.stderr)
    return mirrors

def build(seed, payload, now, fetch=get_json):
    validate_rows(seed)
    if payload.get("schema") != SCHEMA:
        raise ValueError("invalid schema")
    old = validate_rows(payload["rows"])
    if payload.get("latestRound") != len(old) or old[:len(seed)] != seed:
        raise ValueError("stored data differs from seed or is truncated")
    due = due_round(now)
    if len(old) > due:
        raise ValueError("existing data contains future round")
    # Confirm last previously stored round from official source each run.
    if official_round(len(old),fetch) != old[-1]:
        raise ValueError("official previous round conflicts; manual inspection required")
    mirrors = load_mirrors(fetch)
    new = list(old)
    for n in range(len(old)+1,due+1):
        official = official_round(n,fetch)
        for url,rows in mirrors:
            if len(rows)>=n and rows[n-1]!=official:
                raise ValueError(f"round {n}: official/mirror conflict: {url}")
        new.append(official)
        print(f"round {n}: official validated; {sum(len(rows)>=n for _,rows in mirrors)} matching mirror(s)")
        time.sleep(0.3)
    validate_rows(new)
    return {"schema":SCHEMA,"latestRound":len(new),"checkedAt":now.isoformat(timespec="seconds"),
            "source":"동행복권 공식 조회 · 형식/연속성 검증 · 제공된 미러 대조","rows":new}

def main():
    now = datetime.now(KST)
    seed, payload = read_json(SEED), read_json(DATA)
    result = build(seed,payload,now)
    temp = DATA.with_suffix(".json.tmp")
    temp.write_text(json.dumps(result,ensure_ascii=False,separators=(",",":"))+"\n",encoding="utf-8")
    os.replace(temp,DATA)
    print(f"OK: {result['latestRound']} rounds, added {result['latestRound']-payload['latestRound']}")

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print(f"UPDATE FAILED (previous data preserved): {e}",file=sys.stderr)
        sys.exit(1)
