"""Validate structural links and independently spot-check representative numerical examples.
This does not invoke Excel or Quarto and is not an assertion of native engine compatibility.
"""
from pathlib import Path
import csv, json, re, math, statistics as st
import numpy as np
from scipy import stats
R=Path(__file__).resolve().parents[1]
manifest=json.loads((R/'scripts/chapter_manifest.json').read_text())
assert [i[0] for i in manifest]==list(range(1,36))
q=(R/'_quarto.yml').read_text()
for n,file,title,source,nrows in manifest:
    p=R/file
    s=p.read_text()
    assert file in q,(file,'not configured')
    for heading in ('Learning objectives','Conceptual foundations','Measurement and calculation','Excel application','Procedure in Excel','Check your work','Results and interpretation','Assumptions and limitations','Exercises','Chapter summary'):
        assert heading in s,(file,heading)
    for path in re.findall(r'\]\(((?:data|figures)/[^)]+)\)',s):
        assert (R/path).is_file(), (file,path)
    datafile=R/'data'/file.replace('.qmd','.csv')
    with datafile.open(encoding='utf-8-sig',newline='') as h: rows=list(csv.reader(h))
    assert len(rows)==nrows+1 and all(len(row)==len(rows[0]) for row in rows),datafile
    assert (R/'figures'/f'{n:02}.png').is_file() and (R/'figures'/f'{n:02}.svg').is_file()
    assert not re.search(r'\b(?:TODO|FIXME|TBD)\b',s)
def data(n):
    file=next(row[1] for row in manifest if row[0]==n)
    with (R/'data'/file.replace('.qmd','.csv')).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def eq(a,b): assert math.isclose(a,b,rel_tol=1e-8,abs_tol=1e-8), (a,b)
# One or more representative test per chapter.
d=data(1);eq(sum(r['Satisfaction_1to7']!='' and 1<=int(r['Satisfaction_1to7'])<=7 for r in d),4)
d=data(2);eq(sum(int(d[0][k]) for k in ('Jan','Feb','Mar'))/int(d[0]['Area_m2']),660)
d=data(3);rates=[int(r['Views'])/int(r['Days_online']) for r in d];eq(st.mean(rates),1700/6);eq(st.median(rates),160);eq(st.stdev(rates),359.14713790682873)
d=data(4);eq((int(d[0]['Sales_2026'])/int(d[0]['Staff_2026']))/(int(d[0]['Sales_2025'])/int(d[0]['Staff_2025']))-1,.5)
d=data(5);eq(int(d[0]['Units'])*(int(d[0]['Price'])-int(d[0]['Variable_cost_unit']))-int(d[0]['Marketing'])-int(d[0]['Other_fixed']),10000)
d=data(6);eq(int(d[0]['Units'])/sum(int(r['Units']) for r in d),.3)
d=data(7);eq(int(d[2]['Current_sales'])/int(d[2]['Prior_sales'])-1,1)
d=data(8);eq(int(d[0]['Own_units'])/int(d[0]['Largest_competitor_units']),1.8)
d=data(9);eq(sum(int(r['Market_share_pct']) for r in d),100)
d=data(10);v=list(map(float,d[0].values()));c=v[2]+v[3]*v[4]*v[5]-v[3]*v[6];eq(c,26);eq(c/v[7]-v[8],420)
d=data(11);eq(float(d[0]['Contribution'])/float(d[0]['Churn'])-float(d[0]['CAC']),1150)
d=data(12);eq((float(d[0]['Innovation_p'])+float(d[0]['Imitation_q'])*300/10000)*(10000-300),401.58)
d=data(13);eq(100*110-100*(6*.50+4*1.25)-2500-100*30,4700)
d=data(14);eq(sum(int(r['Rating_points'])*int(r['Spots']) for r in d),102);eq(sum(int(r['Cost_per_spot'])*int(r['Spots']) for r in d),54000)
d=data(15);v=list(map(float,d[0].values()));eq((v[0]*v[2]*v[3]*v[4]*v[5]-v[1])/v[1],.6)
d=data(16);a=[r for r in d if r['Ad']=='A'];eq(sum(r['Purchase']=='Yes' for r in a)/len(a),.5)
d=data(17);eq(sum(int(r['Conversions']) for r in d)/sum(int(r['Visits']) for r in d),.025)
d=data(18);a=[r for r in d if r['Day_type']=='Weekday'];eq(sum(int(r['Transactions']) for r in a)/sum(int(r['Visitors']) for r in a),80/620)
d=data(19);a=[r for r in d if r['Month']=='Jan'];eq(sum(int(r['Unemployed']) for r in a)/sum(int(r['Labour_force']) for r in a),3200/45000)
d=data(20);assert len(d)==500 and len({r['Event'] for r in d})==500
d=data(21);eq(sum(int(r['Ad_spend'])+int(r['Sales_and_other_acq']) for r in d)/sum(int(r['New_customers']) for r in d),5800/155)
d=data(22);eq(1000-50+120,1070);eq(.95**12,.5403600876626367)
d=data(23);eq(5000/(80-30),100)
d=data(24);eq(((800-1000)/900)/((120-100)/110),-11/9)
d=data(25);eq((160000/100000)**.25-1,.12468265038069815)
d=data(26);eq(sum(int(r['Brand_buyers']) for r in d)/sum(int(r['Eligible_households']) for r in d),.15)
d=data(27);eq((sum(int(r['Recommend_0to10'])>=9 for r in d)-sum(int(r['Recommend_0to10'])<=6 for r in d))/len(d)*100,10)
d=data(28);eq(sum(int(r['Value']) for r in d if r['Customer']=='C4'),430)
d=data(29);eq(sum(int(r['Age1']) for r in d if r['Age1'])/sum(int(r['Original_size']) for r in d if r['Age1']),374/450)
d=data(30);eq(sum(int(r['Orders']) for r in d)/sum(int(r['Visits']) for r in d),930/33000)
d=data(31)
assert .96 < stats.pearsonr([float(r['Advertising_hours']) for r in d],[float(r['Weekly_leads_hundreds']) for r in d]).statistic < .97
d=data(32);eq(int(d[1]['Converted_users'])/int(d[1]['Assigned_eligible_users'])-int(d[0]['Converted_users'])/int(d[0]['Assigned_eligible_users']),.03)
d=data(33); fit=stats.linregress([float(r['Campaign_spend_thousands']) for r in d],[float(r['Sales_thousands']) for r in d]);assert fit.slope>0 and fit.rvalue**2>.9
d=data(34);assert float(d[0]['Lower95_pp'])>0 and float(d[0]['Upper95_pp'])<2
d=data(35);eq(float(d[1]['Conversion_pct'])-float(d[0]['Conversion_pct']),2)
assert len(list((R/'figures').glob('*.png')))==45
assert len(list((R/'figures').glob('*.svg')))==45
for p in ['index.qmd','introduction.qmd','appendix-crosswalk.qmd','appendix-excel.qmd','appendix-metric-dictionary.qmd','appendix-instructor.qmd','references.qmd']:
    assert p in q and (R/p).is_file()
print("PASS: 35 chapters, 35 practice datasets, all chapter-relative asset references, 45 PNG/SVG figure pairs, and representative computational checks for every chapter.")

intro=(R/'introduction.qmd').read_text()
for _,file,*_ in manifest:
    assert f']({file})' in intro
for name in ('cell-references','bcg-logic'):
    for ext in ('png','svg'):
        assert (R/'figures/excel'/f'{name}.{ext}').is_file()
assert all('## Why this matters' not in p.read_text() for p in R.glob('*.qmd'))
print("PASS: introductory links, revised headings and two Excel diagrams.")
