import json,csv,urllib.request
from pathlib import Path
from datetime import datetime
cases=json.loads(Path("evaluations/task3_cases.json").read_text(encoding="utf-8"))
rows=[]
for c in cases:
 try:
  req=urllib.request.Request("http://127.0.0.1:8002/api/meetings/analyze",data=json.dumps({"transcript":c["transcript"]}).encode(),headers={"Content-Type":"application/json"})
  d=json.loads(urllib.request.urlopen(req,timeout=120).read())
  text=json.dumps(d.get("data",{})).lower()
  matched=sum(x.lower() in text for x in c["expected_requirements"])
  status="REVIEW" if not c["expected_requirements"] else "PASSED" if d.get("success") else "FAILED"
  rows.append({"id":c["id"],"category":c["category"],"status":status,"matched":matched,"expected":len(c["expected_requirements"]),"coverage":round(matched/len(c["expected_requirements"])*100,2) if c["expected_requirements"] else "N/A"})
 except Exception as e:
  rows.append({"id":c["id"],"category":c["category"],"status":"ERROR","matched":0,"expected":len(c["expected_requirements"]),"coverage":0})
 print(c["id"],rows[-1]["status"],rows[-1]["matched"],"/",rows[-1]["expected"])
out=Path("evaluations")/("task3_results_"+datetime.now().strftime("%Y%m%d_%H%M%S")+".csv")
with out.open("w",newline="",encoding="utf-8") as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
print("Report saved:",out)
