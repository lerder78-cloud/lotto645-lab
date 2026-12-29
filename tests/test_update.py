import json
import sys
import unittest
from datetime import datetime
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
import update_lotto as u

SEED = u.read_json(u.SEED)
PAYLOAD = {"schema":u.SCHEMA,"latestRound":len(SEED),"checkedAt":None,"rows":SEED}
NOW = datetime(2026,12,27,9,0,tzinfo=u.KST)
# Synthetic fixture only, NOT a real draw. Never saved to production data.
FIXTURE = [1256,"2026-12-26",1,2,3,4,5,6,7]

def item(r):
    return {"ltEpsd":r[0],"ltRflYmd":r[1].replace("-",""),**{f"tm{i}WnNo":r[i+1] for i in range(1,7)},"bnsWnNo":r[8]}

def make_fetch(new=FIXTURE, conflict=False, missing=False, anchor=SEED[-1], mirrors_available=True):
    def fetch(url, official=False):
        if official:
            if "srchLtEpsd=1255" in url:
                return {"data":{"list":[item(anchor)]}}
            return {"data":{"list":[] if missing else [item(new)]}}
        if not mirrors_available:
            raise RuntimeError("mock mirror unavailable")
        rows=SEED+[([1256,"2026-12-26",1,2,3,4,5,8,7] if conflict else new)]
        return [{"draw_no":r[0],"date":r[1],"numbers":r[2:8],"bonus_no":r[8]} for r in rows]
    return fetch

class Collector(unittest.TestCase):
    def test_seed(self):
        self.assertEqual(len(u.validate_rows(SEED)),1255)
        live=u.read_json(u.DATA)
        self.assertEqual(live["rows"][:len(SEED)],SEED)
        self.assertEqual(len(u.validate_rows(live["rows"])),live["latestRound"])
    def test_schedule(self):
        self.assertEqual(u.due_round(datetime(2026,12,26,21,59,tzinfo=u.KST)),1255)
        self.assertEqual(u.due_round(datetime(2026,12,26,22,0,tzinfo=u.KST)),1256)
    def test_append(self):
        out=u.build(SEED,PAYLOAD,NOW,make_fetch())
        self.assertEqual(out["rows"],SEED+[FIXTURE])
        self.assertEqual(out["latestRound"],1256)
        self.assertEqual(len(PAYLOAD["rows"]),1255)
    def test_no_mirror(self):
        self.assertEqual(u.build(SEED,PAYLOAD,NOW,make_fetch(mirrors_available=False))["rows"][-1],FIXTURE)
    def test_conflict(self):
        with self.assertRaisesRegex(ValueError,"conflict"):
            u.build(SEED,PAYLOAD,NOW,make_fetch(conflict=True))
    def test_missing(self):
        with self.assertRaisesRegex(ValueError,"missing"):
            u.build(SEED,PAYLOAD,NOW,make_fetch(missing=True))
    def test_anchor_conflict(self):
        with self.assertRaisesRegex(ValueError,"conflicts"):
            u.build(SEED,PAYLOAD,NOW,make_fetch(anchor=[1255,"2026-12-19",1,2,3,4,5,6,7]))
    def test_bad_bonus(self):
        with self.assertRaisesRegex(ValueError,"invalid numbers"):
            u.build(SEED,PAYLOAD,NOW,make_fetch(new=[1256,"2026-12-26",1,2,3,4,5,6,6]))
    def test_bad_date(self):
        with self.assertRaisesRegex(ValueError,"invalid date"):
            u.build(SEED,PAYLOAD,NOW,make_fetch(new=[1256,"2026-12-25",1,2,3,4,5,6,7]))
    def test_seed_changed(self):
        p=dict(PAYLOAD,rows=[SEED[0][:]]+SEED[1:])
        p["rows"][0][8]=1
        with self.assertRaisesRegex(ValueError,"differs"):
            u.build(SEED,p,NOW,make_fetch())
if __name__=="__main__":
    unittest.main()
