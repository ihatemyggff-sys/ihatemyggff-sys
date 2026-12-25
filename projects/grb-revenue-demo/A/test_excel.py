import hashlib, os, subprocess, sys, tempfile, unittest
from pathlib import Path
from openpyxl import load_workbook, Workbook
from excel_processor import analyze, process

ROOT = Path(__file__).parent.resolve()
class ExcelTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.src, self.out = self.root/"input.xlsx", self.root/"report.xlsx"
        subprocess.run([sys.executable,str(ROOT/"fixture.py"),str(self.src)], check=True)
    def tearDown(self):
        self.temp.cleanup()
    def test_duplicates(self):
        data = analyze(self.src)
        rejected = [item for item in data["Issues"][1:] if item[1]=="DUP"]
        self.assertEqual(len(rejected),2)
        self.assertTrue(all("duplicate ID" in row[2] for row in rejected))
    def test_reconciles(self):
        data = analyze(self.src)
        s = dict(data["Summary"][1:])
        self.assertEqual(s["accepted_rows"],2)
        self.assertEqual(s["rejected_rows"],8)
        self.assertEqual(s["source_known_cents"],6950)
        self.assertEqual(s["accepted_cents"],3250)
        self.assertEqual(s["excluded_known_cents"],3700)
        self.assertEqual(s["unknown_amount_rows"],2)
        self.assertEqual(s["reconciliation_difference_cents"],0)
        reasons=dict((r[1],r[2]) for r in data["Issues"][1:])
        for key in ["BAD_MISMATCH","BAD_MISSING","BAD_NUMERIC","BAD_AMOUNT","BAD_FORMULA","BAD_FRACTION"]:
            self.assertIn(key,reasons)
    def test_publish_restart_retry(self):
        original = hashlib.sha256(self.src.read_bytes()).hexdigest()
        status = process(self.src,self.out,True)
        self.assertEqual(status,"INTERRUPTED_BEFORE_PUBLISH")
        self.assertFalse(self.out.exists())
        self.assertTrue((self.root/".report.xlsx.pending.xlsx").exists())
        self.assertEqual(process(self.src,self.out),"PUBLISHED")
        check = hashlib.sha256(self.out.read_bytes()).hexdigest()
        self.assertEqual(process(self.src,self.out),"ALREADY_CURRENT")
        self.assertEqual(hashlib.sha256(self.out.read_bytes()).hexdigest(),check)
        self.assertEqual(hashlib.sha256(self.src.read_bytes()).hexdigest(),original)
        self.assertEqual(len(list(self.root.glob("*.xlsx"))),2)
        self.assertFalse((self.root/".report.xlsx.pending.xlsx").exists())
        workbook = load_workbook(self.out,read_only=True)
        self.assertEqual(workbook.sheetnames,["Accepted","Issues","Summary"])
        workbook.close()
    def test_invalid_id_and_formula_safe_retry(self):
        w=Workbook(); s=w.active; s.title="Orders"
        s.append(["id","quantity","unit_price","amount"])
        s.append([None,1,1,1]); s.append(["=1+1",1,1,1]); w.save(self.src)
        self.assertEqual(process(self.src,self.out),"PUBLISHED")
        check=hashlib.sha256(self.out.read_bytes()).hexdigest()
        self.assertEqual(process(self.src,self.out),"ALREADY_CURRENT")
        self.assertEqual(hashlib.sha256(self.out.read_bytes()).hexdigest(),check)
        book=load_workbook(self.out,data_only=False)
        self.assertEqual(book["Issues"].max_row,3)
        self.assertTrue(all(c.data_type!="f" for row in book["Issues"] for c in row))
        book.close()
    def test_schema_rejected(self):
        w=Workbook(); w.active.title="Orders"; w.active.append(["wrong"]); w.save(self.src)
        with self.assertRaises(ValueError):process(self.src,self.out)
        self.assertFalse(self.out.exists())
    def test_cli_exit_codes(self):
        cmd = [sys.executable,str(ROOT/"excel_processor.py"),str(self.src),str(self.out)]
        stopped = subprocess.run(cmd+["--simulate-interruption"],capture_output=True,text=True)
        self.assertEqual(stopped.returncode,75)
        resumed = subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(resumed.returncode,0)
        self.assertIn("PUBLISHED",resumed.stdout)
        repeated = subprocess.run(cmd,capture_output=True,text=True)
        self.assertEqual(repeated.returncode,0)
        self.assertIn("ALREADY_CURRENT",repeated.stdout)
if __name__=="__main__":
    unittest.main(verbosity=2)
