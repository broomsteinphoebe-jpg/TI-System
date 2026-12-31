"""Import observed approved career-site snapshots into the Excel workbook.
Rows with no count, unapproved status or duplicate timestamps are excluded.
"""
import csv
from pathlib import Path
from datetime import datetime, timezone
from openpyxl import load_workbook

ROOT=Path(__file__).resolve().parent
SRC=ROOT/'Talent_Intelligence_Career_Site_Baseline.xlsx'
CSV=ROOT/'career_site_snapshots.csv'
OUT=ROOT/'Talent_Intelligence_Latest.xlsx'

def main():
 w=load_workbook(SRC)
 sh=w['Career Site Snapshots']
 existing={(str(sh.cell(r,1).value)[:10],str(sh.cell(r,2).value),str(sh.cell(r,7).value)) for r in range(5,sh.max_row+1) if sh.cell(r,2).value}
 count=0
 with CSV.open(newline='',encoding='utf-8') as f:
  for row in csv.DictReader(f):
   if row['status']!='Observed' or not row['displayed_count']:continue
   try:dt=datetime.fromisoformat(row['observed_utc'].replace('Z','+00:00')).date();n=int(row['displayed_count'])
   except (ValueError,TypeError):continue
   key=(str(dt),row['company'],row['source_url'])
   if key in existing:continue
   idx=max(sh.max_row+1,12)
   sh.cell(idx,1,dt);sh.cell(idx,1).number_format='mmm d, yyyy'
   values={2:row['company'],3:row['sector'],4:n,5:row['count_type'],6:row['scope'],7:row['source_url'],8:'Automated page observation',9:'Approved collector',12:row['notes']}
   for col,value in values.items():sh.cell(idx,col,value)
   sh.cell(idx,10,f'=IFERROR(LOOKUP(2,1/(($B$5:B{idx-1}=B{idx})*($G$5:G{idx-1}=G{idx})*ISNUMBER($D$5:D{idx-1})),$D$5:D{idx-1}),"")')
   sh.cell(idx,11,f'=IF(OR(D{idx}="",J{idx}="",J{idx}=0,E{idx}<>"Exact displayed"),"",(D{idx}-J{idx})/J{idx})')
   sh.cell(idx,11).number_format='0.0%'
   existing.add(key);count+=1
 sh.auto_filter.ref=f'A4:L{max(sh.max_row,504)}'
 w.save(OUT)
 print(f'Imported {count} approved observations into {OUT.name}')

if __name__=='__main__':main()
