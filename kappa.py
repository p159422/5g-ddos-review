"""Agreement between the authors' relevance judgments and a second, independent screener.

1. The second screener opens data/second_screener_sheet.csv (48 corpus records, shuffled,
   no judgments shown) and fills the last column with yes (on topic) or no, judging each title
   against the review question: AI-based detection or mitigation of DoS/DDoS (or of intrusions
   that include DoS) in a 5G, 6G, edge, fog or IoT setting.
2. Save the file, then run from the review folder:  python scripts/kappa.py
Prints raw agreement and Cohen's kappa against data/precision_check.csv."""
import csv

first = {r["openalex_id"]: r["on_topic"].strip().lower().startswith("yes")
         for r in csv.DictReader(open("data/precision_check.csv", encoding="utf-8"))}
second = {}
for r in csv.DictReader(open("data/second_screener_sheet.csv", encoding="utf-8")):
    v = r["your_judgment (yes/no)"].strip().lower()
    if v in ("yes", "y", "no", "n"):
        second[r["openalex_id"]] = v.startswith("y")

ids = [i for i in first if i in second]
if not ids:
    raise SystemExit("No judgments found in data/second_screener_sheet.csv yet.")
n = len(ids)
a = sum(first[i] and second[i] for i in ids)          # both yes
d = sum((not first[i]) and (not second[i]) for i in ids)  # both no
po = (a + d) / n
p1 = sum(first[i] for i in ids) / n
p2 = sum(second[i] for i in ids) / n
pe = p1 * p2 + (1 - p1) * (1 - p2)
kappa = (po - pe) / (1 - pe) if pe < 1 else float("nan")
print(f"records judged by both: {n}")
print(f"raw agreement: {po:.1%}")
print(f"Cohen's kappa: {kappa:.2f}")
print("disagreements:", [i for i in ids if first[i] != second[i]])
