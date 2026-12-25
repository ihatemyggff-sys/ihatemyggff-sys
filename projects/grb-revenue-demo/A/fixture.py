from openpyxl import Workbook
from sys import argv
w = Workbook()
s = w.active
s.title = "Orders"
s.append(["id","quantity","unit_price","amount"])
for row in [
    ("A001",2,12.50,25.00), ("A002",3,2.50,7.50),
    ("DUP",1,5,5), ("DUP",2,5,10),
    ("BAD_MISMATCH",2,5,9), ("BAD_MISSING",None,5,5),
    ("BAD_NUMERIC",1,"five",5), ("BAD_AMOUNT",1,3,None),
    ("BAD_FORMULA",1,3,"=1+2"), ("BAD_FRACTION",1.5,2,3)]:
    s.append(row)
w.save(argv[1] if len(argv)>1 else "synthetic.xlsx")
