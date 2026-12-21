"""Rebuild the original teaching chapters, data, and static figures.
Requires Python 3, numpy, matplotlib, scipy. No network or private data.
The generated .qmd files can also be edited directly; rerunning replaces them.
"""
from pathlib import Path
import csv, math, statistics as st, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from scipy import stats
ROOT=Path(__file__).resolve().parents[1]
for d in ('data','figures'): (ROOT/d).mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.labelcolor':'#334155','xtick.color':'#334155','ytick.color':'#334155','axes.titleweight':'bold','figure.facecolor':'white','axes.facecolor':'white','axes.grid':True,'grid.alpha':.18,'axes.grid.axis':'y','axes.axisbelow':True})
COL=['#176B87','#E07A40','#499A83','#64748B','#8B5CF6','#C64F65']
CH=[]
def lines(s):
    return [x.strip() for x in s.strip().split('\n') if x.strip()]
def bullet(s): return '\n'.join('- '+x for x in lines(s))
def numbered(s): return '\n'.join(f'{i}. {x}' for i,x in enumerate(lines(s),1))
def render_table(headers, rows):
    def fmt(x):
        if x is None: return '—'
        if isinstance(x,float): return str(round(x,6))
        return str(x).replace('|','\\|')
    return '| '+' | '.join(map(fmt,headers))+' |\n| '+' | '.join(['---']*len(headers))+' |\n'+'\n'.join('| '+' | '.join(map(fmt,r))+' |' for r in rows)
def plot(n, title, xlabel, ylabel, x, series, kind='bar', **kw):
    fig,ax=plt.subplots(figsize=(9,5.0),layout='constrained')
    if kind=='bar':
        xx=np.arange(len(x)); w=.78/max(1,len(series))
        for i,(label,y) in enumerate(series):
            ax.bar(xx+(i-(len(series)-1)/2)*w,y,width=w*.9,label=label,color=COL[i%len(COL)])
        ax.set_xticks(xx,x,rotation=kw.get('rotation',0)); ax.axhline(0,color='#475569',lw=.7)
    elif kind=='line':
        for i,(label,y) in enumerate(series):
            ax.plot(x,y, marker='o' if len(x)<16 else None, linewidth=2.5,label=label,color=COL[i%len(COL)])
    elif kind=='scatter':
        for i,(label,y) in enumerate(series):
            ax.scatter(x,y,s=65,label=label,color=COL[i%len(COL)],alpha=.85)
        if kw.get('fit'):
            coef=np.polyfit(x,series[0][1],1); z=np.linspace(min(x),max(x),80); ax.plot(z,np.polyval(coef,z),color=COL[1],ls='--',label='Fitted line')
    elif kind=='pie':
        ax.grid(False); ax.pie(series[0][1], labels=x,autopct='%1.0f%%',startangle=90,colors=COL[:len(x)],wedgeprops={'edgecolor':'white','linewidth':1.5})
    if kind!='pie':
        ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
        if kw.get('ylim'): ax.set_ylim(*kw['ylim'])
        if kw.get('percent'): ax.yaxis.set_major_formatter(PercentFormatter(100))
        if len(series)>1 or kw.get('fit'): ax.legend(frameon=False,loc='best')
    ax.set_title(title,pad=12)
    if n==25: ax.set_xticks(x)
    savefig(fig,n)
def savefig(fig,n):
    fig.savefig(ROOT/'figures'/f'{n:02}.png',dpi=175,bbox_inches='tight')
    fig.savefig(ROOT/'figures'/f'{n:02}.svg',bbox_inches='tight')
    plt.close(fig)
def chapter(n,slug,title,source,question,objectives,concept,formula,headers,rows,steps,worked,interpret,limits,practice,answers,summary,figcaption,chart=None,extra=''):
    p=ROOT/'data'/f'{n:02}-{slug}.csv'
    with p.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f); w.writerow(headers); w.writerows(rows)
    if chart: plot(n,*chart)
    file=f'{n:02}-{slug}.qmd'
    CH.append((n,file,title,source,len(rows)))
    preview=rows[:12]
    table=render_table(headers,preview)
    if len(rows)>12: table+=f'\n\n*Preview of the first {len(preview)} records; download the full {len(rows)}-row dataset.*'
    doc=f"""# {title}

**Learning question:** {question}

**Curriculum connection:** {source}. The example data in this chapter are synthetic and independently designed for this book.

## Learning objectives

By the end of this chapter, you should be able to:

{bullet(objectives)}

## Why this matters

{concept.strip()}

## Concept and calculation

{formula.strip()}

## Work along in Excel

[Download the practice dataset](data/{p.name}).

Open the CSV in Excel, check the column types, and **save a working copy as an Excel workbook (.xlsx)** before entering formulas. Keep row 1 as the header; the first data row is row 2. Formulas in this book use English Excel function names and comma separators. In some locales Excel requires semicolons instead.

{table}

### Guided steps

{numbered(steps)}

### Check your work

{worked.strip()}

## Visualise and interpret

![{figcaption}](figures/{n:02}.png){{fig-alt="{figcaption}" width="95%"}}

{interpret.strip()}

## What the analysis cannot tell us

{bullet(limits)}

{extra.strip()}

## Try it yourself

{numbered(practice)}

<details>
<summary>Reveal suggested answers</summary>

{answers.strip()}

</details>

## Chapter summary

{bullet(summary)}

**Reporting prompt:** In one or two sentences, describe your result with its units, denominator, comparison or reference period, and one limitation. Explain what additional evidence would help a marketing manager act responsibly.
"""
    # Correct markdown target (generator string intentionally uses literal braces only where needed).
    (ROOT/file).write_text(doc,encoding='utf-8')


# PART I — spreadsheet and descriptive foundations
chapter(1,'data-quality','Data organisation, cleaning and validation','Paper-inspired: Exercise 1',
'How can we trust our results if the data entering the spreadsheet are wrong?',
'''Identify observations, variables and units.
Distinguish missing, invalid and unusual values.
Sort and filter without breaking row integrity.
Apply data validation and document cleaning decisions.''',
'''Imagine a tourism retailer recording monthly sales, store size and customer feedback. A misplaced decimal or a score outside the permitted scale can change a ranking. Before calculating anything, identify the **unit of observation**: here, one store. A variable records a property of that observation. Numerical variables can be counts or measured quantities; categorical variables describe groups. An identifier is a label, not a quantity to average.

A tidy table has one header, one record per row, consistent units, no merged cells, and no subtotals mixed into raw records. Preserve an untouched copy of the input; keep corrections in a separate working sheet and record their reason.''',
'''**Validation** enforces a rule at entry; **cleaning** investigates data already collected. Missing is not the same as zero. For a valid 1–7 satisfaction scale, neither 0 nor 9 is permissible, while a blank means there is no recorded score. Investigate before correcting or excluding. Use unique identifiers to check duplication; do not assume that two customers with identical values are the same person.''',
['Store','Area_m2','Jan_revenue','Feb_revenue','Mar_revenue','Satisfaction_1to7'],[['S01',80,12000,13000,15000,6],['S02',120,25000,24000,26000,5],['S03',100,18000,17500,19000,9],['S04',50,9000,11000,10000,None],['S05',150,30000,32000,29000,7],['S06',90,16000,16500,17000,4]],
'''Select the input table and choose Insert > Table; confirm My table has headers. Save a separate raw copy.
Select B2 and use View > Freeze Panes to retain both headers and identifiers. Sort by Area_m2, selecting the entire table. Use Data > Filter to display areas greater than 90 m².
Select F2:F7, choose Data > Data Validation and set Whole number between 1 and 7. Allow blank if appropriate. Existing invalid entries still need investigation.
Add G1: Data_check. In G2 enter `=IF(F2="","Missing",IF(AND(ISNUMBER(F2),F2>=1,F2<=7),"Valid","Investigate"))`; fill through G7.
Apply conditional formatting to G2:G7 to highlight Investigate. Record a decision separately; never silently change the 9 to 7.''',
'''S03 has an invalid value, S04 has a missing value, and four scores are valid. There are six observations, not six usable satisfaction scores. Store S05 has the highest March revenue ($29,000). Sorting does not change that result if the entire table moves together.''',
'''The chart counts validity statuses, not customer satisfaction. It makes the different problems visible so you can investigate their sources. A valid score is not necessarily a truthful measure: validity rules cannot detect a valid number entered for the wrong store.''',
'''A missing value is not automatically zero.
An unusually high but permissible sale may be genuine; check the source rather than deleting it.
Filters hide records rather than delete them, and many ordinary formulas still include hidden rows.
If the original data cannot be verified, document how you handled the problem.''',
'''Identify what one row represents and name one numerical and one categorical variable.
Use a filter to show stores larger than 90 m². How many are visible?
Try entering 8 into a validated blank cell. Explain what validation does and does not prove.''',
'''1. One store; revenue is numeric, Store is an identifier.
2. Three stores (S02, S03, S05).
3. Excel should reject the value if the Stop alert is active; validation detects rule violations, not accuracy within the allowed range.''',
'''Keep a raw copy and a reasoned cleaning log.
Use validation, filtering and conditional formatting as separate tools.
Never confuse missing values with numeric zero.''',
'Four valid scores, one missing score and one out-of-range score.',('Audit satisfaction data','Validation status','Stores',['Valid','Missing','Investigate'],[('Stores',[4,1,1])],'bar'))

chapter(2,'formulas','Excel formulas, references and standardisation','Paper-inspired: Exercise 1',
'Which store performs best after accounting for its size?',
'''Write and copy formulas without shifting the wrong references.
Use relative, absolute and mixed references.
Calculate quarterly revenue, averages and revenue per square metre.
Interpret normalised metrics alongside totals.''',
'''A larger store may naturally sell more; comparing sales totals alone can misrepresent productivity. Standardisation divides an outcome by a meaningful exposure or resource, such as floor area, staff hours or visitors. Do not interpret it as a statistical z-score unless you actually subtract a mean and divide by a standard deviation.''',
'''Quarterly revenue = January + February + March. Mean monthly revenue = quarterly revenue / 3. Sales per square metre = revenue / floor area. Excel references: `B2` changes across rows and columns; `$B$2` locks both; `$B2` locks the column; `B$2` locks the row. An Excel percentage formula generally returns a fraction (0.20); format as Percentage to display 20%, rather than multiplying by 100 as well.''',
['Store','Area_m2','Jan','Feb','Mar'],[['Small',50,10000,11000,12000],['Medium',80,15000,16000,17000],['Large',150,25000,26000,27000]],
'''In F1 type Q1; in F2 enter `=SUM(C2:E2)`. Fill down to F4.
In G1 type Monthly_average; enter `=AVERAGE(C2:E2)` in G2 and fill down.
In H1:J1 type Jan_per_m2, Feb_per_m2, Mar_per_m2. In H2 enter `=C2/$B2`; copy horizontally to J2 and down to row 4.
In K1 type Q1_per_m2; in K2 enter `=IF(B2>0,F2/B2,"")`; fill down.
Format monetary cells as currency; display per-m² revenues to two decimals. Compare F2:F4 with K2:K4 using separate units.''',
'''Small: Q1 $33,000; monthly mean $11,000; Q1 revenue per m² $660. Medium: $48,000 and $600/m². Large: $78,000 and $520/m². The largest store wins on total revenue, the smallest on revenue per unit of space.''',
'''The bar chart standardises sales to floor area. A smaller shop can generate less money overall yet use its space more intensively. If rent is high or product categories differ, this productivity measure may not correspond to profitability.''',
'''Use a positive denominator and the same period and units for all stores.
Average monthly revenue gives equal weight to months; a weighted measure may be preferable if operating days differ.
Do not copy a reference blindly: inspect the formula in the first and last rows.
Sales per square metre does not capture margin, rent or location quality.''',
'''Calculate March revenue per square metre for Large.
Explain why $B2 rather than B2 is used when copying across columns.
If Large's area were 130 m² instead, what would quarterly revenue per m² become?''',
'''1. $180/m². 2. The column stays B (area), while the row can vary across stores. 3. $600/m²; the numerator is unchanged.''',
'''SUM and AVERAGE summarise values; references make calculations scalable.
Use mixed references for formulas copied in multiple directions.
Choose denominators that make comparisons fair, not just convenient.''',
'Quarterly revenue per square metre is highest for the small store.',('Sales productivity by floor area','Store','Revenue per m² ($)',['Small','Medium','Large'],[('Q1',[660,600,520])],'bar'))

chapter(3,'descriptive-statistics','Descriptive statistics and comparable measures','Paper-inspired: Exercise 2 (video exposure and conditional averages); expanded descriptive statistics',
'How should we compare videos of different ages and lengths?',
'''Calculate mean, median, range and sample standard deviation.
Normalise viewership by exposure duration and length.
Use AVERAGEIFS to summarise subgroups without treating association as causation.
Identify skew and explain why weighted and unweighted averages differ.''',
'''A new video with 2,000 views in two days may be more popular per day than an older video with 5,000 views in 20 days. Descriptive statistics turn a set of observations into summaries of centre, spread and distribution. A mean is useful but sensitive to extreme values; a median is the middle observation and is more resistant to skew. A mode is useful for repeated categories or values (it is undefined if no values repeat).''',
'''Views per day = views / days online. Views per minute = views / video length (not minutes watched). Mean = sum / count. Sample variance is the sum of squared deviations from the sample mean divided by n − 1; standard deviation is its square root and has the original units. Use `STDEV.S` for sample data and `STDEV.P` for a complete population. Quartiles split ordered data into four parts; IQR = Q3 − Q1.''',
['Video','Minutes','Days_online','Views','Presenter_group'],[['V01',8,10,1200,'A'],['V02',20,20,5000,'B'],['V03',10,2,2000,'A'],['V04',15,10,900,'B'],['V05',12,5,1000,'A'],['V06',10,10,400,'B']],
'''Add F1 Views_per_day and G1 Views_per_minute. Enter `=IF(C2>0,D2/C2,"")` in F2 and `=IF(B2>0,D2/B2,"")` in G2; fill down.
In I1:J1 write Statistic and Value. In J2 calculate `=AVERAGE(F2:F7)`; J3 `=MEDIAN(F2:F7)`; J4 `=MAX(F2:F7)-MIN(F2:F7)`; J5 `=STDEV.S(F2:F7)`; J6 `=QUARTILE.INC(F2:F7,3)-QUARTILE.INC(F2:F7,1)`.
In J7 calculate group A's mean daily views: `=AVERAGEIFS(F2:F7,E2:E7,"A")`; in J8 change the criterion to "B".
Compare `=SUM(D2:D7)/SUM(C2:C7)` with `=AVERAGE(F2:F7)`. Insert a column chart of daily views by video.''',
'''Daily views: 120, 250, 1,000, 90, 200 and 40. Mean = 283.33, median = 160, range = 960, sample SD ≈ 359.15. Group A's mean is 440; group B's is 126.67. Total views / total days = 10,500 / 57 ≈ 184.21 views per video-day; the two averages answer different questions.''',
'''V03 is a clear high observation and pulls the mean above the median. An unweighted mean treats each video equally; a weighted aggregate gives longer-observed videos more influence. Describe the distribution, then investigate topic, publication date and promotion before attributing the difference to a presenter group.''',
'''Views per minute of video is not engagement or watch time.
Small or unequal groups can produce unstable means.
An observed subgroup difference does not prove the subgroup characteristic caused the difference.
Daily view rates may decay sharply after release; dividing by age assumes a useful average.''',
'''Which video has the highest raw views? Which has the highest views per day?
Why is the mean larger than the median?
Calculate group B's views per minute mean.''',
'''1. V02 has 5,000 views; V03 has 1,000 views/day. 2. V03 is far above the other daily rates. 3. (250 + 60 + 40)/3 = 116.67 views per minute.''',
'''Report centre and variability rather than one average.
Normalise by meaningful exposure when comparison demands it.
Subgroup summaries are descriptive and require caution.''',
'Video-level daily views vary widely; V03 drives the right tail.',('Views per day, not just total views','Video','Views/day',['V01','V02','V03','V04','V05','V06'],[('Views/day',[120,250,1000,90,200,40])],'bar'))

chapter(4,'sales-performance','Sales performance and salesperson productivity','Paper-inspired: Exercise 3',
'Did a region improve because it became more productive or simply added staff?',
'''Calculate revenue per salesperson in two periods.
Compare absolute and percentage changes.
Build a clustered column chart with a clearly defined baseline.
Distinguish operational explanations from demonstrated causes.''',
'''Sales managers frequently compare regions with very different headcounts. Revenue per salesperson is a resource-normalised indicator. It may reveal a region whose sales grew despite a reduction in staff, or a region whose total sales increased while individual productivity declined.''',
'''Revenue per salesperson = regional revenue / headcount. Growth = (current − previous) / previous. Compare percentage growth in productivity with percentage growth in headcount; use fractional Excel outputs formatted as percentages. Headcount is a proxy for resources and may not represent hours actually worked.''',
['Territory','Staff_2025','Sales_2025','Staff_2026','Sales_2026'],[['North',10,100000,8,120000],['East',20,200000,25,210000],['South',15,150000,15,180000],['West',5,85000,7,119000]],
'''F1: Sales_per_rep_2025; F2 `=C2/B2`. G1: Sales_per_rep_2026; G2 `=E2/D2`.
H1: Productivity_growth; H2 `=IF(F2>0,G2/F2-1,"")`. I1: Staff_growth; I2 `=IF(B2>0,D2/B2-1,"")`. Fill down through row 5.
J1: Revenue_growth; J2 `=IF(C2>0,E2/C2-1,"")`. Fill down. Format H:J as Percentage.
Sort the entire table by Staff_growth. Select Territory along with H:I using Ctrl/Cmd or add the data series via Select Data. Insert a clustered column chart and label the vertical axis Percentage change.''',
'''North: productivity +50%, staff −20%, revenue +20%. East: productivity −16%, staff +25%, revenue +5%. South: productivity +20%, staff 0%, revenue +20%. West: productivity 0%, staff +40%, revenue +40%.''',
'''North improved efficiency as measured by revenue per person while reducing headcount. East's sales grew, but growth did not keep pace with staffing growth. West illustrates proportional growth in workforce and revenue, leaving productivity unchanged.''',
'''Productivity is not effort; territories vary in opportunity, product demand and sales mix.
Headcount should be measured consistently (consider full-time equivalents).
Revenue is not profit, and staff changes may be responses to market conditions rather than their cause.''',
'''Calculate East's revenue per rep in both years.
Which territory had the highest revenue growth? The greatest productivity growth?
What alternative explanations could account for North's result?''',
'''1. $10,000 and $8,400. 2. West (+40%) and North (+50%), respectively. 3. Market demand, larger accounts, price changes, technology, or changes in which employees remain.''',
'''Compare performance with a meaningful baseline and denominator.
Absolute, percentage and per-person changes answer different questions.
Use clear clustered charts and avoid causal claims from descriptive patterns.''',
'Growth in revenue per salesperson compared with the change in staffing.',('Change in productivity and staffing','Territory','Change (%)',['North','East','South','West'],[('Revenue per rep',[50,-16,20,0]),('Headcount',[-20,25,0,40])],'bar',{'percent':True}) if False else ('Change in productivity and staffing','Territory','Change (%)',['North','East','South','West'],[('Revenue per rep',[50,-16,20,0]),('Headcount',[-20,25,0,40])],'bar'))

chapter(5,'profit','Revenue, cost, profit and return on revenue','Paper-inspired: Exercise 4',
'How can one business generate more revenue yet convert less of it into profit?',
'''Calculate total revenue, cost, contribution and operating profit.
Calculate return on revenue using a clearly defined cost base.
Compare business size and margin over time.
Construct a combination chart and recognise its limitations.''',
'''Revenue records sales value; it is not the money left over. Variable cost changes with units (within the model), whereas fixed or period costs do not vary directly with units sold over the relevant range. Contribution is revenue less variable costs; operating profit subtracts the relevant fixed and marketing costs. The label “net profit” should only be used if the cost definition actually includes all required costs, including taxes and financing where appropriate.''',
'''Revenue = units × price. Variable costs = units × cost per unit. Contribution = revenue − variable costs. Illustrative operating profit = contribution − marketing costs − other fixed costs. Return on revenue = operating profit / revenue; use percent formatting.''',
['Year','Company','Units','Price','Variable_cost_unit','Marketing','Other_fixed'],[[2024,'A',1000,100,60,10000,20000],[2024,'B',800,100,50,8000,12000],[2025,'A',1100,100,60,11000,20000],[2025,'B',850,100,50,8500,12000],[2026,'A',1200,100,60,12000,20000],[2026,'B',900,100,50,9000,12000]],
'''H1 Revenue: `=C2*D2`; I1 Variable_cost: `=C2*E2`; J1 Contribution: `=H2-I2`; K1 Operating_profit: `=J2-F2-G2`; L1 Return_on_revenue: `=IF(H2>0,K2/H2,"")`. Fill rows 2–7.
Format H:K as currency and L as percent. Create a summary table by year and company (a PivotTable can sum revenue and profit; calculate margin from aggregated totals).
Insert a column chart comparing profits and a separate line chart for margins. Optionally use Insert > Combo: profit columns and margin lines on a percentage secondary axis; label both axes and do not compare their heights.''',
'''For 2024, A revenue $100,000, contribution $40,000, profit $10,000, margin 10%. B revenue $80,000, contribution $40,000, profit $20,000, margin 25%. In 2026 A profit $16,000 (13.33% margin) and B profit $24,000 (26.67% margin).''',
'''B earns higher profit despite a smaller revenue base, because the cost structure is different. The chart uses two vertically aligned panels to compare levels and rates without a misleading dual axis. A secondary-axis chart is another option but must clearly identify both units.''',
'''Define costs consistently; gross, operating and net margins are not interchangeable.
Positive contribution does not guarantee positive profit.
A casually scaled secondary axis may create a spurious impression of co-movement.
Seasonality and accounting differences may distort comparisons.''',
'''Compute A's 2025 operating profit and margin.
What happens to 2026 B profit if marketing cost rises to $12,000?
Explain why revenue growth may not increase profit.''',
'''1. $13,000 and 11.82%. 2. $21,000 (23.33% margin). 3. Costs, discounts and product mix can change concurrently.''',
'''Calculate revenue and costs before margin.
Compare absolute profit and margin separately.
Use transparent units and definitions.''',
'Profit in dollars and return on revenue in percent, shown in aligned panels.')
fig,axs=plt.subplots(2,1,figsize=(9,6),layout='constrained',sharex=True)
for i,(lab,pf,mar) in enumerate([('A',[10000,13000,16000],[10,13000/110000*100,16000/120000*100]),('B',[20000,22000,24000],[25,22000/85000*100,24000/90000*100])]):
    axs[0].bar(np.arange(3)+(i-.5)*.34,pf,width=.3,color=COL[i],label=lab); axs[1].plot(np.arange(3),mar,color=COL[i],marker='o',label=lab)
axs[0].set(ylabel='Profit ($)',title='Operating profit and return on revenue'); axs[0].legend(frameon=False); axs[1].set(ylabel='Margin (%)',xlabel='Year',xticks=np.arange(3),xticklabels=[2024,2025,2026]); axs[1].yaxis.set_major_formatter(PercentFormatter()); savefig(fig,5)

chapter(6,'market-share','Market share and relative market share','Paper-inspired: Exercise 5',
'How strong is a brand compared with the market and its largest competitor?',
'''Define a market and calculate unit or value share.
Distinguish market share from relative share.
Interpret shares and verify their denominator.''',
'''A company can sell many units but capture little of a large market. Market share locates its performance within a competitive category. Specify the product category, geography, period and unit of analysis. Value share can differ from unit share because premium brands earn more per unit.''',
'''Market share = focal firm sales / total market sales. Relative market share = focal firm sales / largest **other** competitor's sales, using the same definition. Relative share is a ratio, not a percentage-point difference; the market leader may have a ratio above one.''',
['Brand','Units'],[['A',3000],['B',4000],['C',2000],['D',1000]],
'''C1 Share: `=IF(SUM($B$2:$B$5)>0,B2/SUM($B$2:$B$5),"")`; fill down. Format as Percentage.
D1 Largest_other: in D2 enter `=MAX(B3:B5)` for A; for B, `=MAX(B2,B4:B5)` in D3. In D4 enter `=MAX(B2:B3,B5)`; in D5 enter `=MAX(B2:B4)`. Alternatively, use MAXIFS with Brand criteria excluding the current brand.
E1 Relative_share; E2 `=IF(D2>0,B2/D2,"")`; fill down. Reconcile C2:C5 to 100% with SUM.
Select Brand and Share and insert a pie or bar chart. Use direct labels and clearly state that this covers all four brands.''',
'''A: 30% share, relative 0.75. B: 40% share, relative 1.33 (4,000 / 3,000). C: 20%, relative 0.50. D: 10%, relative 0.25. Market units = 10,000.''',
'''A sells three quarters as many units as B. B sells about 1.33 times as many units as its closest competitor A. Shares sum to 100% only when the data cover the same mutually exclusive, exhaustive market.''',
'''A brand's share can rise while its own sales fall if total market sales fall faster.
Market definition matters; a national segment is not necessarily a local segment.
Missing competitors distort the denominator.
Revenue share should not be compared directly with unit share.''',
'''If A sells 3,500 units and others remain unchanged, what is its share?
Why is B's relative share not 1?
What might make a value share exceed a unit share?''',
'''1. 3,500 / 10,500 = 33.33%. 2. B's benchmark is the largest other firm, A. 3. A higher average selling price than competing products.''',
'''Define the market before dividing.
Use relative share to compare with a competitor, not the entire market.
Reconcile total shares and distinguish units from value.''',
'The four brands account for the complete illustrative market.',('Unit share by brand','','',['A','B','C','D'],[('Share',[30,40,20,10])],'pie'))

chapter(7,'growth','Growth rates and percentage-point changes','Paper-inspired: Exercise 5',
'What does a percentage increase actually mean?',
'''Compute absolute change and growth rate.
Distinguish percentage change from percentage-point change.
Recognise base effects and undefined growth from zero.''',
'''Relative growth is especially useful when comparing markets of different size. But very small baselines can create spectacular percentage gains without substantial revenue. A rate or share changing over time should also be described in percentage points.''',
'''Growth = (ending − beginning) / beginning. Absolute change = ending − beginning. For shares, percentage-point change = (ending fraction − beginning fraction) × 100. Example: share moves from 20% to 25%: +5 percentage points, or +25% relative growth.''',
['Market','Prior_sales','Current_sales'],[['A',100000,120000],['B',10000,11000],['C',100,200],['D',20000,16000],['E',0,500]],
'''D1 Absolute_change; D2 `=C2-B2`. E1 Growth; E2 `=IF(B2>0,C2/B2-1,"")`. Fill down.
Format column E as Percentage. Report E's growth as not defined, rather than infinite or 0%.
Plot markets A–D in a column chart of growth. Keep a zero reference line. Inspect absolute changes beside the chart.''',
'''A: $20,000 and 20%; B: $1,000 and 10%; C: $100 and 100%; D: −$4,000 and −20%; E: $500 increase and undefined growth.''',
'''C grew fastest proportionally, but A added much more sales value. A declining market has negative growth. Growth at a zero baseline cannot be expressed by the usual formula.''',
'''A negative baseline can make simple percentage growth misleading.
Choose comparable periods (avoid comparing different season lengths).
Growth does not measure market share, margin or causal performance.
Percentage points and percentages are not interchangeable.''',
'''Sales grow from 400 to 500, then fall to 400. What are the two growth rates?
A conversion rate moves from 3% to 4%. Report both changes.
Which market in the dataset contributed the most extra sales?''',
'''1. +25% followed by −20%. 2. +1 percentage point; +33.33% relative. 3. A (+$20,000).''',
'''Always state the base and period.
Check denominators and show absolute changes.
Do not multiply a fraction by 100 and also apply percentage format.''',
'Percentage growth shows a strong base effect for small market C.',('Market growth rates','Market','Growth (%)',['A','B','C','D'],[('Growth',[20,10,100,-20])],'bar'))

chapter(8,'portfolio-matrix','Portfolio analysis: the BCG growth-share matrix','Paper-inspired: Exercise 5',
'How should we organise a portfolio by market growth and competitive position?',
'''Calculate market growth and relative market share for business units.
Build and label a scatterplot with explicit quadrant cutoffs.
Interpret stars, cash cows, question marks and dogs without automatic prescriptions.''',
'''A growth-share matrix is a strategic heuristic. Each point represents a business unit or product line in its relevant market. One dimension reflects relative competitive strength; the other indicates market growth. A high-growth market may require resources to expand, while a strong market position may generate cash. The matrix is not a cash-flow forecast.''',
'''Use relative market share = focal unit sales / largest other competitor's sales. Market growth = total current category sales / prior total category sales − 1. Here the thresholds are relative share 1 and 10% growth. The original appendix uses a different growth dividing line; select and justify the threshold for your context.''',
['Product','Own_units','Largest_competitor_units','Prior_market_units','Current_market_units'],[['A',1800,1000,10000,11500],['B',1500,1000,10000,10300],['C',400,1000,10000,12000],['D',300,1000,10000,10200]],
'''F1 Relative_share: `=B2/C2`; G1 Market_growth: `=E2/D2-1`. Fill down to row 5.
H1 Category: `=IF(F2>=1,IF(G2>=10%,"Star","Cash cow"),IF(G2>=10%,"Question mark","Dog"))`; fill down.
Select F:G and Insert > Scatter (markers only). Add Product labels using Add Data Labels > Value From Cells where available; use series names or manual labels otherwise.
Add vertical and horizontal reference lines at x=1, y=10% (create two additional two-point series); label axes. Our figure uses a conventional reversed x-axis so the high-share quadrants are on the left; ordinary ascending x is also valid when labels are correct.''',
'''A Star (1.8, 15%); B Cash cow (1.5, 3%); C Question mark (0.4, 20%); D Dog (0.3, 2%).''',
'''A combines relative leadership and growth. B is an established competitor in a slower market. C faces an expanding market but has a smaller position. D has a weaker position in a slower market. Investigate margins, capital needs, complementarities and competitive dynamics before selecting a strategy.''',
'''Quadrant thresholds are analytical choices, not natural laws.
Growth does not necessarily indicate attractiveness or profitability.
Products near a cutoff may change category with measurement error.
A portfolio matrix does not establish when a product should be abandoned.''',
'''Reclassify C if its relative share becomes 1.2.
What happens to A if the high-growth threshold rises to 18%?
Name two strategic considerations omitted from the matrix.''',
'''1. Star. 2. Cash cow at the new threshold. 3. Profitability and synergies, for example.''',
'''Calculate and label both dimensions consistently.
Treat the categories as discussion prompts.
State cutoffs and examine sensitivity to them.''',
'Growth-share matrix with illustrative 10% growth and unit relative-share thresholds.')
fig,ax=plt.subplots(figsize=(9,5.5),layout='constrained'); ax.axvline(1,color='#475569',ls='--'); ax.axhline(10,color='#475569',ls='--')
for x,y,t in [(1.8,15,'A'),(1.5,3,'B'),(.4,20,'C'),(.3,2,'D')]:
    ax.scatter(x,y,s=140,color=COL[0]); ax.annotate(t,(x,y),xytext=(8,7),textcoords='offset points',fontweight='bold')
for x,y,t in [(1.65,23,'Stars'),(.43,23,'Question marks'),(1.65,-2,'Cash cows'),(.43,-2,'Dogs')]:
    ax.text(x,y,t,ha='center',color='#334155',fontweight='bold')
ax.set(xlim=(2.1,0),ylim=(-4,25),xlabel='Relative market share (ratio; high to low)',ylabel='Market growth (%)',title='Illustrative growth-share matrix'); savefig(fig,8)

chapter(9,'brand-positioning','Brand positioning and bubble charts','Paper-inspired: Exercise 6',
'How can three metrics reveal different competitive positions?',
'''Explain each axis and bubble size in a three-variable map.
Construct a bubble chart from brand data.
Use nested IF to create categories and link chart titles to cells.
Interpret observations cautiously.''',
'''Brand awareness is the share of a defined population that recognises a brand. Perceived quality is an attitude rating, which may be measured only among people aware of the brand. Market share is a behavioural market metric. A bubble chart represents two quantitative variables as position, and a third as marker area.''',
'''Awareness fraction = aware respondents / eligible respondents. Perceived quality = average survey score within a stated group. Market share = brand's market sales / total sales. Use actual shares as bubble sizes; categorical sizes (low, medium, high) are possible if clearly labelled and not mistaken for exact proportions.''',
['Brand','Awareness_pct','Quality_1to7','Market_share_pct'],[['A',80,6.0,35],['B',65,3.5,25],['C',28,6.5,12],['D',20,2.5,8],['E',52,4.9,20]],
'''E1 Share_band; E2 `=IF(D2<10,"Low",IF(D2<20,"Medium","High"))`; fill down.
Select B:D and Insert > Scatter > Bubble. Assign X=Awareness_pct, Y=Quality_1to7, Bubble size=Market_share_pct.
Add Brand labels. Fix awareness to 0–100 and quality to 1–7. Use an annotation explaining that bubble AREA represents share.
Put a descriptive chart title in G2. Select the chart title and enter an equals sign followed by the cell reference (if supported) to link the title. Change G2 and check it updates.''',
'''A has 80% awareness, quality 6/7 and 35% share. C has quality 6.5/7 but only 28% awareness and 12% share. B has 65% awareness and a quality score of 3.5. E is exactly 20% and is classified High using the chosen threshold.''',
'''C combines stronger perceived quality with limited awareness; this is a descriptive opportunity to investigate. A has a large share and strong awareness. B's lower perceived quality warrants research. Bubble area must be proportional to share rather than radius; otherwise large values are visually exaggerated.''',
'''Quality measured among aware respondents may not generalise to the full population.
Small bubbles do not prove poor marketing.
Do not infer that awareness caused share; both may reflect brand size or demand.
Avoid arbitrary chart cutoffs that exaggerate differences.''',
'''Which brand has the highest quality score? The highest market share?
What group would an exactly 10% share enter?
What research might explain C's market position?''',
'''1. C (6.5); A (35%). 2. Medium. 3. Consumer awareness/consideration research, distribution availability, prices and trial barriers.''',
'''Use positions for two measures and area for a third.
Communicate the data dimensions and the population.
Make conditional classifications and visual labels explicit.''',
'Brand awareness and perceived quality, with bubble area proportional to market share.')
fig,ax=plt.subplots(figsize=(9,5.4),layout='constrained')
for i,(lab,x,y,z) in enumerate([('A',80,6,35),('B',65,3.5,25),('C',28,6.5,12),('D',20,2.5,8),('E',52,4.9,20)]):
    ax.scatter(x,y,s=z*22,color=COL[i],alpha=.68,edgecolor='#334155'); ax.annotate(lab,(x,y),ha='center',va='center',fontweight='bold',color='white')
ax.set(xlim=(0,100),ylim=(1,7),xlabel='Brand awareness (%)',ylabel='Perceived quality (1–7)',title='Brand positioning: bubble area = market share'); savefig(fig,9)

# PART III — customer economics and decision models
chapter(10,'clv','Customer lifetime value (CLV)','Paper-inspired: Exercise 7; simplified and finite-horizon models',
'How much expected economic value does a newly acquired customer generate over time?',
'''Distinguish revenue from customer contribution.
Calculate simplified CLV and build a finite-horizon cohort model.
Understand churn, acquisition cost, discounting and timing assumptions.''',
'''A subscription service earns revenue from memberships and purchases but incurs service costs and acquisition expenditure. CLV summarises expected future contribution, not gross lifetime revenue. It is useful for understanding retention programmes and acquisition efficiency, but it is a model, not a known future amount. Define the unit as one newly acquired customer or an explicitly named cohort.''',
'''With constant contribution c per active month, churn probability h, and first active month included, undiscounted indefinite CLV = c/h − acquisition cost (h > 0). A finite model: active customers at month t = N₀(1−h)^(t−1); monthly contribution = active customers × c. Present value discounts each month's expected contribution by (1+d)^t if received at month end. Subtract acquisition cost once, at time zero. Define c = membership fee + purchase frequency × purchase value × gross margin − frequency × service cost.''',
['Month','Initial_customers','Membership_fee','Purchases_per_month','Order_value','Gross_margin','Service_cost_order','Monthly_churn','Acquisition_cost','Monthly_discount'],[[i,100,30,2,80,.10,10,.05,100,.01] for i in range(1,13)],
'''Keep row 2 as the authoritative scenario inputs; values below it are replicated only to show the dataset's format. In K1 enter Active_customers; K2 `=$B$2`; K3 `=K2*(1-$H$2)`; copy K3 down to K13.
L1 Contribution_per_active; L2 `=$C$2+$D$2*$E$2*$F$2-$D$2*$G$2`; fill down. M1 Monthly_contribution; M2 `=K2*L2`; fill down.
N1 Discounted_contribution; N2 `=M2/(1+$J$2)^A2`; fill down. In N15 calculate `=SUM(N2:N13)-$B$2*$I$2`; divide by B2 in N16 for per-customer net CLV.
In N17 enter `=IF(H2>0,L2/H2-I2,"")` for indefinite undiscounted CLV. Format H,F,J as percentages; display expected active counts rounded but preserve underlying precision.
Plot active customers over time and monthly contribution in separate graphs. Change the churn assumption in H2 and inspect how the curves change.''',
f'''Contribution per active month = $26. The cohort starts with 100 customers and retains an expected {100*.95**11:.2f} in month 12. Undiscounted infinite CLV = $420. Finite 12-month net discounted cohort contribution is ${sum(100*.95**(i-1)*26/1.01**i for i in range(1,13))-10000:,.2f}, or ${(sum(100*.95**(i-1)*26/1.01**i for i in range(1,13))-10000)/100:,.2f} per initial customer. Do not round expected customer counts before multiplying.''',
'''The active cohort shrinks geometrically. The indefinite value differs from the 12-month estimate because it includes future contributions beyond the horizon and does not discount them. Changing the time convention or using end-of-period survival will alter results.''',
'''Assume stable monthly churn and contribution only when defensible.
A churn rate of zero makes the indefinite no-discount expression undefined.
The cohort estimate is expected value, not a literal fractional person or guaranteed money.
Acquisition cost and ongoing service cost must be defined consistently.''',
'''Compute contribution if fee rises to $35 with all other drivers fixed.
Compute indefinite CLV at 10% churn and original $26 contribution.
Identify why lowering churn may also increase service cost.''',
'''1. $31. 2. $26 / 0.10 − $100 = $160. 3. A retention programme may require extra support, incentives or service quality investment.''',
'''Build transparent contribution and survival schedules.
State horizon, discount and timing assumptions.
Use sensitivity analysis rather than treating CLV as exact.''',
'Expected active customers decline over a 12-month subscription cohort.',('Cohort survival under 5% monthly churn','Month','Expected active customers',list(range(1,13)),[('Active',[100*.95**i for i in range(12)])],'line'))

chapter(11,'sensitivity','What-if, sensitivity and scenario analysis','Paper-inspired: Exercises 7–11',
'What happens to a model when uncertain inputs change?',
'''Distinguish inputs, calculations and outputs.
Perform one-way and two-way sensitivity analysis.
Identify thresholds and communicate scenarios without treating them as predictions.''',
'''Managers rarely know exact lifetime value, future demand or campaign response. A sensitivity analysis deliberately changes inputs to inspect output consequences, holding others constant. A scenario is a coherent combination of inputs (for example, high costs and low demand). A break-even threshold asks what input value makes a chosen outcome zero.''',
'''Using simplified CLV: CLV = monthly contribution / monthly churn − CAC. Holding contribution and CAC constant illustrates one-way sensitivity. A grid of contributions × churn illustrates two-way sensitivity. If CLV = 0 then churn = contribution / CAC (if CAC > 0), but any threshold outside the feasible domain is not meaningful.''',
['Churn','Contribution','CAC'],[[.02,25,100],[.04,25,100],[.06,25,100],[.08,25,100],[.10,25,100]],
'''D1 CLV; D2 `=IF(A2>0,B2/A2-C2,"")`; fill through D6. Format A as percentage and D as currency. Insert a line chart of churn against CLV.
For a two-way grid, enter candidate contributions 20, 25, 30 across G1:I1 and churn fractions .02,.05,.10 in F2:F4.
In G2 enter `=IF($F2>0,G$1/$F2-$C$2,"")`; fill across and down. Apply a colour scale. Use row and column locks correctly.
Create a separate scenario input cell and model output if using Data > What-If Analysis > Goal Seek. Set CLV output to 0 by changing contribution or a feasible churn input; verify analytically.''',
'''At churn 2%, net CLV $1,150; 4% $525; 6% $316.67; 8% $212.50; 10% $150. At 5% churn and $20 contribution, CLV is $300. A $100 CAC with $25 contribution breaks even at 25% churn under the simple model.''',
'''The steepest changes occur near low churn, because value is inversely related to churn. A two-way grid shows whether some combinations reverse the decision. The chart is a deterministic model, not empirical evidence about retention interventions.''',
'''Extreme input combinations may be impossible or implausible.
Changing a price can alter demand, churn and service costs simultaneously.
Do not present scenarios as probabilities unless probabilities are separately justified.
Goal Seek can produce infeasible outputs; validate the result.''',
'''Find CLV at $30 contribution and 6% churn.
If CAC is $150 and churn is 5%, what monthly contribution breaks even?
Explain how sensitivity differs from forecast validation.''',
'''1. $400. 2. $7.50. 3. Sensitivity maps consequences of assumptions; validation compares predictions with independent observations.''',
'''Build models from editable inputs.
Compare one-way and multi-way cases with consistent definitions.
Distinguish conditional outputs from observed facts.''',
'Estimated net CLV under different churn assumptions.',('CLV sensitivity to monthly churn','Churn (%)','Net CLV ($)',[2,4,6,8,10],[('CLV',[1150,525,25/.06-100,212.5,150])],'line'))

# Diffusion scenario parameters in raw CSV; model rows are built below.
chapter(12,'bass-diffusion','The Bass diffusion model','Paper-inspired: Exercise 8; Bass (1969)',
'How might a new product spread through a potential market?',
'''Identify market potential and innovation/imitation parameters.
Calculate new and cumulative adopters period by period.
Compare diffusion scenarios and distinguish model curves from observed forecasts.''',
'''A new service may initially attract consumers independently of prior adopters, then grow as others learn from existing adopters. The Bass model formalises these two mechanisms in a parsimonious model of first-time adoption. It is particularly instructive because simple assumptions generate non-linear patterns.''',
'''Let m be total market potential, p the innovation coefficient, q the imitation coefficient, and Nₜ₋₁ cumulative prior adopters. Discrete approximation: new adopters nₜ = (p + q·Nₜ₋₁/m)·(m−Nₜ₋₁). Update Nₜ = Nₜ₋₁ + nₜ. The first period uses the initial cumulative adopters; constrain increments to the remaining market and nonnegative plausible parameters. Parameters reflect a model mechanism, not direct measurements of advertising effects.''',
['Scenario','Market_potential','Innovation_p','Imitation_q','Initial_adopters'],[['Base',10000,.03,.38,0],['Slow_seed',10000,.005,.50,0],['Fast_innovation',10000,.08,.15,0],['Preseeded',10000,.03,.38,1000]],
'''Use the first row (Base) as inputs B2:E2. In G1:I1 write Period, New_adopters, Cumulative. G2=0, H2=0, I2 `=$E$2`.
G3 `=G2+1`; H3 `=MIN($B$2-I2,MAX(0,($C$2+$D$2*I2/$B$2)*($B$2-I2)))`; I3 `=I2+H3`. Copy G3:I3 through row 32 (period 30).
Create three more blocks, adapting B2:E2 to B3:E3, B4:E4 and B5:E5 respectively; check all references.
Insert a line chart of cumulative adoption for all scenarios. In another line chart compare period-by-period new adopters (exclude the initial seed from new adoption).''',
'''Base period 1: (0.03 + 0.38 × 0/10,000) × 10,000 = 300. Period 2: (0.03 + 0.38 × 300/10,000) × 9,700 = 401.58. Cumulative period 2 = 701.58. Preseeded period 1: (0.03 + 0.38×0.1)×9,000 = 612 new adopters.''',
'''The cumulative curve approaches the assumed market potential. New adoption may rise before falling as fewer potential buyers remain. Innovation affects early adoption, imitation increases the role of previously adopted customers, and initial seeding changes the starting point. The panels make the stock (cumulative) and flow (new) distinction visible.''',
'''The simple model does not account for repeat purchases, competing products, shocks or changing market size.
Parameters need calibration from data for genuine forecasting; the supplied values are illustrative.
A similar cumulative curve can arise from different underlying mechanisms.
Never infer the causal effect of advertising merely from a fitted p.''',
'''Calculate new adopters at N=2,000 under the base scenario.
What happens to new adoption when N approaches m?
Explain what a higher q changes and what it cannot prove.''',
'''1. (0.03 + 0.38×0.2)×8,000 = 848. 2. Remaining non-adopters decline and new adoption approaches zero. 3. The modeled dependence on prior adoption increases; it does not prove word-of-mouth causally drove real purchases.''',
'''Distinguish new adoption from cumulative adoption.
Simulate the model recursively.
Use plausible assumptions and validate predictions on independent data.''',
'Bass scenarios: cumulative adoption and period-by-period new adoption.')
fig,axs=plt.subplots(2,1,figsize=(9,7),layout='constrained',sharex=True)
for j,(lab,p,q,N) in enumerate([('Base',.03,.38,0),('Slow seed',.005,.5,0),('Fast innovation',.08,.15,0),('Preseeded',.03,.38,1000)]):
    ns=[0]; cs=[N]
    for _ in range(30):
        new=min(10000-N,max(0,(p+q*N/10000)*(10000-N))); N+=new; ns.append(new); cs.append(N)
    axs[0].plot(range(31),cs,color=COL[j],lw=2,label=lab); axs[1].plot(range(31),ns,color=COL[j],lw=2)
axs[0].set(title='Bass adoption scenarios',ylabel='Cumulative adopters'); axs[0].legend(frameon=False,ncol=2); axs[1].set(ylabel='New adopters',xlabel='Period'); savefig(fig,12)

chapter(13,'revenue-management','Revenue and yield management','Paper-inspired: Exercise 9; airline capacity, demand, refunds and overbooking',
'How do pricing, capacity, no-shows and refunds jointly affect revenue and profit?',
'''Distinguish capacity, demand, bookings and passengers served.
Build a price-by-price scenario model with overbooking and refunds.
Compare revenue- and profit-maximising scenarios while acknowledging uncertainty and fairness.''',
'''Hotels, flights and tours have perishable inventory: an empty seat after departure cannot be sold later. Price and capacity allocation influence revenue. Overbooking can reduce expected unused capacity but creates risks for customers, service recovery and operational disruption. This is a simplified deterministic educational model, not a recommendation to overbook.''',
'''Assume demand = max(0, base demand × [1 + ε × (price/base price − 1)]), using a local linear approximation. Bookings = min(demand, capacity × (1+overbook allowance)); no-shows ≈ bookings × no-show rate; bumped = max(0, bookings−no-shows−capacity); served = min(capacity, bookings−no-shows). Gross revenue = price × bookings; refunds = price × (no-shows × refund fraction + bumped × compensation fraction). Net revenue = gross revenue − refunds; profit = net revenue − fixed cost − served × variable cost.''',
['Price','Capacity','Base_price','Base_demand','Demand_slope','Overbook','No_show','No_show_refund','Bump_refund','Fixed_cost','Cost_per_served'],[[p,100,100,160,-.9,.10,.05,.50,1.25,2500,30] for p in range(100,221,20)],
'''Use first-row B2:K2 as fixed assumptions. In L1 Demand enter `=ROUND(MAX(0,$D$2*(1+$E$2*(A2/$C$2-1))),0)`.
M1 Bookings: `=MIN(L2,ROUND($B$2*(1+$F$2),0))`; N1 No_shows: `=ROUND(M2*$G$2,0)`; O1 Bumped: `=MAX(0,M2-N2-$B$2)`; P1 Served: `=MIN($B$2,M2-N2)`.
Q1 Gross: `=A2*M2`; R1 Refunds: `=A2*(N2*$H$2+O2*$I$2)`; S1 Net_revenue: `=Q2-R2`; T1 Profit: `=S2-$J$2-P2*$K$2`. Copy L2:T2 down to row 8.
Check P≤capacity and all counts nonnegative. Insert lines for net revenue and profit versus price; use MAX and INDEX/MATCH or visually inspect the grid. Change one scenario driver at a time.''',
'''At $100: demand 160, bookings 110, no-shows 6 (Excel rounds .5 away from zero), bumped 4, served 100, gross $11,000, refunds $800, net $10,200 and profit $4,700. At $140 the grid reaches net revenue $13,930 and profit $8,520; both peak at $140 in this specific grid. The maximum is conditional on these assumptions; in other settings net revenue and profit can peak at different prices.''',
'''Higher price raises revenue per booking but eventually reduces demand. The profit curve need not peak at the same price as net revenue because passengers served incur variable costs. Compensation and no-shows matter; a booking is not the same as a passenger carried. At very high prices the demand approximation must not become negative.''',
'''The model uses expected rates and simplified integer rounding; real no-shows and demand are stochastic.
Linear demand is only an approximation within a plausible range.
Airline refund rules and passenger protections vary; do not use these invented fractions as policy.
Revenue maximisation ignores fairness, denied boarding, reputation and safety constraints.''',
'''Change the allowance to zero and compare price $100 bookings and bumped counts.
Why is a high gross revenue not necessarily the highest profit?
How could a hotel adapt this model?''',
'''1. Bookings 100, no-shows 5, bumped 0, served 95. 2. Refunds and service costs differ. 3. Replace seats with rooms and include cancellations, length-of-stay, room costs and service recovery.''',
'''Separate booking demand, served customers and refunds.
Compare profit and net revenue under explicitly stated assumptions.
Treat the model as a decision aid with uncertainty and customer impact.''',
'Illustrative net revenue and profit across ticket prices.')
def xround(x): return math.floor(x+.5) if x>=0 else math.ceil(x-.5)
prices=list(range(100,221,20)); revs=[]; profits=[]
for p in prices:
    d=xround(max(0,160*(1-.9*(p/100-1)))); b=min(d,110); ns=xround(b*.05); bump=max(0,b-ns-100); served=min(100,b-ns); rev=p*b-p*(ns*.5+bump*1.25); revs.append(rev); profits.append(rev-2500-served*30)
plot(13,'Price, net revenue and profit under fixed assumptions','Ticket price ($)','Dollars',prices,[('Net revenue',revs),('Profit',profits)],'line')

# Advertising and campaign analytics
chapter(14,'grp','Reach, frequency and advertising schedules','Paper-inspired: Exercise 10',
'How can media placements achieve exposure within a budget?',
'''Distinguish reach, frequency, ratings and gross rating points.
Calculate GRPs and cost per rating point.
Build a constrained schedule using lookup formulas and validation.''',
'''Reach measures unique audience coverage; frequency measures average exposure count among those reached. Gross rating points (GRPs) aggregate exposures expressed relative to the target population. Multiple schedules can yield identical GRPs with different reach/frequency combinations. A rating point is one percent of the defined population for a placement.''',
'''GRP = reach expressed on a 0–100 scale × average frequency = sum of placement ratings × spots. Spend = sum(cost per spot × spots). Cost per rating point = spend / GRPs. Do not multiply percentages twice; if ratings are stored as fractions, multiply the resulting summed fraction by 100 to express rating points.''',
['Show','Rating_points','Cost_per_spot','Spots'],[['A',20,10000,2],['B',15,7500,2],['C',12,7000,1],['D',10,6000,2],['E',8,5000,0],['F',5,3500,0]],
'''In D2:D7 apply whole-number validation 0–4. E1 GRPs: `=B2*D2`; F1 Spend: `=C2*D2`; fill down.
In E8 enter `=SUM(E2:E7)`; F8 `=SUM(F2:F7)`; G8 `=IF(E8>0,F8/E8,"")` for CPP.
In I2 enter a dropdown using Data Validation > List and source A2:A7. J2 `=XLOOKUP(I2,$A$2:$A$7,$B$2:$B$7,"")`; K2 look up cost with C range. For older Excel use `=VLOOKUP(I2,$A$2:$C$7,2,FALSE)` and index 3 for cost.
Try alternative spot counts subject to total budget $60,000, no more than four distinct shows, and at most four spots per show. Add a COUNTIF(D2:D7,">0") check and compare total GRPs.''',
'''Initial schedule: 40+30+12+20 = 102 GRPs, cost $54,000, CPP $529.41, four active shows. Another feasible plan A=2, B=3, C=1, D=1 costs $55,500 and yields 107 GRPs. The task is to explore schedules, not assert global optimality without solving the constrained problem.''',
'''Two campaigns with reach 80% and frequency 2 versus reach 40% and frequency 4 both produce 160 GRPs. Aggregate exposure cannot determine unique audience without overlap information. The figure depicts the different proportions reached, not individuals' exact exposure histories.''',
'''GRP can exceed 100 because exposures repeat.
Ratings are estimates and may not represent actual attention.
Exposure, conversion and incremental sales are distinct.
A schedule that maximises GRP may not optimise profit or target audience fit.''',
'''Calculate GRPs for 60% reach and frequency 2.5.
How much does one extra A spot cost and add?
If you add one B spot and remove one D spot, does the original schedule stay within $60,000?''',
'''1. 150 GRPs. 2. $10,000 and 20 GRPs. 3. Cost $55,500, GRPs 107: yes, with four active shows.''',
'''GRPs represent total exposure rather than unique reach.
Use lookup, validation and budget constraints to build a schedule.
Interpret exposure alongside campaign outcomes.''',
'Equal 160 GRPs can correspond to different reach and frequency combinations.')
fig,axs=plt.subplots(1,2,figsize=(9,4.7),layout='constrained')
for ax,count,frequency,lab in zip(axs,[16,8],[2,4],['Campaign A','Campaign B']):
    for i in range(20): ax.scatter(i%5,3-i//5,s=220,color=COL[0] if i<count else '#DCE3EA')
    ax.set(title=f'{lab}: {count*5}% reach × {frequency}',xlim=(-.6,4.6),ylim=(-.6,3.6),aspect='equal');ax.axis('off')
fig.suptitle('Same GRPs, different audience coverage',fontweight='bold',fontsize=13);savefig(fig,14)

chapter(15,'roi','Direct marketing return on investment','Paper-inspired: Exercise 11',
'What response, conversion and average order value would make a campaign break even?',
'''Model the response-to-purchase funnel.
Calculate cost per response, cost per customer, ROAS and ROI.
Identify break-even order value and interpret incremental contribution.''',
'''Direct marketing often starts with a set of contacts, only some of whom respond, and only some respondents buy. A model connects these stages to revenue and costs. An attributed purchase is not necessarily incremental: some customers may have purchased anyway. Use incremental contribution wherever estimating campaign return, or label the estimate as an attribution-based scenario.''',
'''Responses = contacts × response rate. Purchases = responses × purchase rate among responders. Revenue = purchases × average order value. Contribution = revenue × contribution margin. Net campaign contribution = contribution − campaign cost. ROI = net campaign contribution / campaign cost. ROAS = revenue / ad spend (not necessarily total campaign cost).''',
['Contacts','Campaign_cost','Response_rate','Purchase_given_response','Average_order','Contribution_margin'],[[10000,5000,.08,.25,100,.40]],
'''G1 Responses: `=A2*C2`; H1 Purchases: `=G2*D2`; I1 Revenue: `=H2*E2`.
J1 Contribution: `=I2*F2`; K1 Net: `=J2-B2`; L1 ROI: `=IF(B2>0,K2/B2,"")`.
M1 Cost_response: `=IF(G2>0,B2/G2,"")`; N1 Cost_customer: `=IF(H2>0,B2/H2,"")`; O1 Break_even_order: `=IF(H2*F2>0,B2/(H2*F2),"")`.
Format rates and ROI as percentage. Change average order value from $100 to $60 then $120 and observe ROI. Use a separate scenario table with AOVs and formulas referencing expected purchases, margin and cost.''',
'''800 responses, 200 purchases, $20,000 revenue, $8,000 contribution, $3,000 net, ROI 60%. Cost/response $6.25; cost/customer $25. Break-even AOV = $62.50. For whole-dollar order amounts, $63 is the smallest strictly positive ROI under unchanged assumptions.''',
'''A modeled 60% ROI means each campaign dollar generates $0.60 net incremental contribution if all modeled purchases are genuinely incremental. A high volume of cheap responses need not translate into profitable sales.''',
'''Do not include total existing baseline revenue in incremental ROI.
Contribution margin should exclude campaign cost if that cost is subtracted separately.
Zero campaign cost gives an undefined ratio.
Attribution alone cannot establish incrementality; experiments or credible comparison designs are needed.''',
'''What is ROI at $60 AOV?
What if the conversion among responders drops to 15%?
Explain why a 4× ROAS does not imply 300% ROI.''',
'''1. (200×60×.4−5000)/5000 = −4%. 2. 120 purchases, $4,800 contribution, ROI −4%. 3. ROAS compares revenue to advertising spend; ROI includes contribution margins and the relevant costs.''',
'''Model contacts, responses and conversions separately.
Subtract relevant campaign costs from incremental contribution.
State whether outcomes are attributed or causally estimated.''',
'The direct campaign funnel: contacts, responses and purchases (linear zero-baseline counts).')
fig,ax=plt.subplots(figsize=(9,4.3),layout='constrained');ax.barh(['Purchases','Responses','Contacts'],[200,800,10000],color=[COL[2],COL[1],COL[0]])
ax.set(xlabel='Count',title='Direct marketing funnel'); 
for i,v in enumerate([200,800,10000]): ax.text(v+180,i,f'{v:,}',va='center')
ax.set_xlim(0,11200);savefig(fig,15)

chapter(16,'pivot-tables','PivotTables and segmented marketing analytics','Paper-inspired: Exercise 12',
'How can we summarise many customer-level records without writing hundreds of formulas?',
'''Create a PivotTable with rows, columns, values and filters.
Choose sums, counts and averages deliberately.
Distinguish purchase share from conversion rate and average basket size.''',
'''A PivotTable dynamically summarises a rectangular dataset. Rows and columns define grouping dimensions; Values define the aggregation; Filters select a subset. A change from sum to mean changes the analytical question. When a purchase indicator equals 1 for purchase and 0 for no purchase, its average is the conversion rate if the unit is one eligible visit.''',
'''Total purchases = sum of 0/1 purchase indicator. Conversion rate = average indicator (when complete), or sum / count of eligible visits. Purchase share = group purchases / all purchases in the chosen total. Average order value (buyers only) excludes non-buyers; revenue per visit includes them as zero.''',
['Visit','Ad','Segment','Minutes','Pages','Purchase','Value'],[[1,'A','New',3,2,'No',0],[2,'A','New',9,5,'Yes',120],[3,'A','Returning',8,6,'Yes',100],[4,'A','Returning',2,1,'No',0],[5,'B','New',6,4,'Yes',80],[6,'B','Returning',5,3,'No',0],[7,'B','Returning',10,7,'Yes',160],[8,'B','New',4,2,'No',0]],
'''H1 Purchase_flag; H2 `=IF(F2="Yes",1,IF(F2="No",0,""))`; fill down.
Select A1:H9, Insert > PivotTable, New Worksheet. Drag Minutes to Values and change Value Field Settings to Average.
Move Ad to Rows; Segment to Columns. Add Pages and Value as Average. Add Purchase_flag as Sum and separately Average; rename to Purchases and Conversion rate, format rate as percent.
Add Purchase to Filters. Choose Yes to inspect buyers (average purchase value); remove filter for conversion calculation. To see purchase share, add Purchase_flag as Sum again and use Show Values As > % of Column Total.
Refresh the PivotTable after modifying its source; use an Excel table to include new appended rows.''',
'''A: 2/4 purchases = 50% conversion, revenue $220, average value per visit $55. B: 2/4 = 50%, revenue $240, $60 per visit. Each contributes 50% of overall purchases. Returning customers for A have one purchase from two visits, so 50% conversion.''',
'''The chart separates conversion rate (identical across ads) from average order value among purchasers ($110 vs $120). If you filter to purchasers only, the average of Purchase_flag becomes 100%; it no longer describes overall conversion.''',
'''Do not treat % of column total as conversion rate.
A filter changes the population and denominator.
Refresh after data edits; blank purchase indicators may distort counts.
Observed segment differences are not evidence that an ad caused purchase.''',
'''Find mean minutes for Advertisement A.
Find revenue per visit for B and average among buyers.
What happens to conversion if you filter to Yes?''',
'''1. (3+9+8+2)/4 = 5.5 minutes. 2. $60 per visit; $120 among 2 buyers. 3. It becomes 100% within the selected buyer-only subset, so it is not a meaningful measure of overall conversion.''',
'''Choose the right grouping and aggregation.
Retain correct denominators and understand filters.
Distinguish revenue share, conversion and order value.''',
'Both advertisements convert 50%, while mean buyer order value differs.')
fig,axs=plt.subplots(1,2,figsize=(9,4.8),layout='constrained')
axs[0].bar(['A','B'],[50,50],color=COL[:2]);axs[0].set(title='Conversion',ylabel='Eligible visits converted (%)',ylim=(0,100))
axs[1].bar(['A','B'],[110,120],color=COL[:2]);axs[1].set(title='Average order value (buyers)',ylabel='Dollars per order',ylim=(0,140));fig.suptitle('Equal conversion, different buyer spending',fontweight='bold');savefig(fig,16)

chapter(17,'ad-effectiveness','Comparing advertising effectiveness','Paper-inspired: Exercise 12; expanded campaign rate metrics',
'Does the ad with the most conversions have the best performance?',
'''Compare raw totals, rates and cost efficiency.
Calculate CTR, conversion, CPA and revenue per visit.
Investigate segmentation and recognise selection and aggregation bias.''',
'''Different campaigns generate different volumes of impressions and visits. Raw conversions measure scale; rates measure an outcome relative to an eligible denominator. Use consistent attribution windows, conversion definitions and eligibility across campaigns. When visits are not unique customers, call the ratio conversions per visit, not a customer probability.''',
'''CTR = clicks / impressions; landing-page conversion = conversions / visits; CPA = campaign cost / acquisitions; revenue per visit = revenue / visits. ROAS = attributed revenue / ad spend. Aggregate rates using summed numerators / summed denominators, not unweighted averages of rates.''',
['Ad','Impressions','Clicks','Visits','Conversions','Spend','Attributed_revenue'],[['A',200000,12000,10000,200,1000,6000],['B',40000,2500,2000,100,300,2500]],
'''H1 CTR: `=IF(B2>0,C2/B2,"")`; I1 Conversion_rate: `=IF(D2>0,E2/D2,"")`; J1 CPA: `=IF(E2>0,F2/E2,"")`; K1 Revenue_per_visit: `=IF(D2>0,G2/D2,"")`; L1 ROAS: `=IF(F2>0,G2/F2,"")`. Fill down.
Apply percent to H:I, currency to J:K, number with × label to ROAS. Create separate charts of count and percent rather than putting both on an unlabelled common axis.
For pooled conversion enter `=SUM(E2:E3)/SUM(D2:D3)` and compare against `=AVERAGE(I2:I3)`. Segment the source data by relevant pre-treatment groups if available.''',
'''A conversion 2%, CPA $5, CTR 6%, $0.60 per visit; B conversion 5%, CPA $3, CTR 6.25%, $1.25 per visit. ROAS 6× and 8.33×. Pooled conversion 300/12,000 = 2.5%; simple mean of two rates = 3.5%.''',
'''A produces more total acquisitions, while B leads on the rate and CPA. A change in visitor mix can alter aggregate rates even if every segment's performance is unchanged; this is why segmented comparisons may reveal Simpson's paradox. A randomised A/B test can help separate effects from selection.''',
'''Attribution rules and repeat visits can bias metrics.
Do not average percentages without considering denominator sizes.
Audience differences, season and targeting confound observational comparisons.
Zero acquisitions makes CPA undefined, not zero.''',
'''Calculate total CPA across both ads.
Which generates more revenue per visit?
Why does the pooled rate differ from the mean of the two rates?''',
'''1. $1,300 / 300 = $4.33. 2. B ($1.25). 3. A has five times as many visits, so the pooled rate is closer to A's rate.''',
'''Measure scale, efficiency and economics separately.
Aggregate using the correct denominator.
Use causal designs to evaluate incrementality.''',
'Advertisement B has a higher conversion rate, despite fewer total conversions.',('Conversion rate by campaign','Advertisement','Conversions per 100 visits',['A','B'],[('Rate',[2,5])],'bar'))

chapter(18,'retail-traffic','Retail traffic, conversion and basket analysis','Paper-inspired: Exercise 13',
'When do visits turn into purchases, and what might a retailer learn?',
'''Summarise traffic by hour and day type.
Calculate items per visitor, conversion, average basket and revenue per visitor.
Compare traffic profiles and interpret seasonal patterns.''',
'''Foot traffic measures entries, not necessarily unique people. Transaction counts measure purchases, and item counts measure basket volume. These distinctions help managers plan staffing, replenishment and promotional timing. A weekday and a weekend may have different profiles; if you aggregate multiple days, consider exposure and the number of observed days.''',
'''Conversion = transactions / visitors (if one transaction per converting visit). Items per visitor = items / visitors. Items per transaction = items / transactions. Average transaction value = revenue / transactions. Revenue per visitor = revenue / visitors.''',
['Day_type','Hour','Visitors','Transactions','Items','Revenue'],[['Weekday',9,100,10,20,300],['Weekday',12,250,25,50,750],['Weekday',15,120,30,90,900],['Weekday',18,150,15,30,450],['Saturday',9,130,26,52,780],['Saturday',12,300,60,150,1800],['Saturday',15,240,72,216,2160],['Saturday',18,180,45,135,1350]],
'''G1 Conversion: `=IF(C2>0,D2/C2,"")`; H1 Items_per_visitor: `=IF(C2>0,E2/C2,"")`; I1 Basket_items: `=IF(D2>0,E2/D2,"")`; J1 ATV: `=IF(D2>0,F2/D2,"")`; K1 Revenue_per_visit: `=IF(C2>0,F2/C2,"")`. Fill to row 9.
Create a PivotTable with Hour in Rows, Day_type in Columns, and Visitors then Items then Transactions as Sums. For ratios, divide the aggregated numerators by aggregated denominators in a summary area.
Select the resulting hourly totals and insert a line chart for each day type. Label the time interval (here selected hours). Repeat using items and items per visitor. Compare patterns using identical scales.''',
'''Weekday 12:00 is busiest (250 visitors), while 15:00 has the most transactions (30), highest conversion (25%) and revenue ($900). Saturday 15:00: 72/240 = 30% conversion, 3 items per transaction, $30 ATV, $9 revenue per visitor.''',
'''Saturday attracts more visitors at noon. On both day types, the 15:00 observation converts more efficiently than noon. A busy time may require staff even if conversion is low; restocking also depends on units sold, not just visits.''',
'''Repeated entries, staff movements and group visits can distort footfall.
Simple time comparisons can reflect weather, holidays, promotions or opening hours.
Collect sufficient comparable days before extrapolating.
Do not average hourly conversion rates without weighting by traffic.''',
'''Calculate weekday total conversion across the four hours.
What is Saturday noon's items per visitor?
Which time has more weekday visitors but fewer purchases than 15:00?''',
'''1. 80/620 = 12.90%. 2. 150/300 = 0.5. 3. 12:00 (250 versus 120 visitors, 25 versus 30 purchases).''',
'''Traffic, transactions, items and revenue are separate concepts.
Normalise by traffic or transaction counts.
Evaluate comparable day types and exposure.''',
'Traffic profiles show different midday and afternoon patterns.',('Hourly customer visits','Hour','Visitors',[9,12,15,18],[('Weekday',[100,250,120,150]),('Saturday',[130,300,240,180])],'line'))

chapter(19,'secondary-time-series','Secondary data, time series and geographic comparison','Paper-inspired: Exercise 14',
'How can we transform an official-looking data table into a valid comparison?',
'''Import and document secondary data.
Calculate time and geographic summaries with appropriate weights.
Create monthly line and geographic bar charts.
Distinguish trends, seasonality and cross-sectional differences.''',
'''Secondary data have already been collected for another purpose. Inspect the source, variable definitions, dates, geographical coverage and revision history. Excel offers web-table import in supported editions; copy a documented CSV if the import feature is unavailable. A labour market indicator is useful for understanding regional conditions, but the same principles apply to visitor nights, arrivals and tourism employment.''',
'''Unemployment rate = unemployed / labour force. An unweighted mean of state rates treats all states equally; a national rate requires sum of unemployed / sum of labour force (or a labour-force-weighted average). Monthly average within a state should be described as the average of available months, not necessarily an annual official rate.''',
['Region','Month','Unemployed','Labour_force'],[['A','Jan',600,10000],['A','Feb',550,10000],['A','Mar',500,10000],['B','Jan',2400,30000],['B','Feb',2100,30000],['B','Mar',1800,30000],['C','Jan',200,5000],['C','Feb',250,5000],['C','Mar',250,5000]],
'''E1 Rate; E2 `=IF(D2>0,C2/D2,"")`; fill down and format percent.
In G1:H1 enter Region and Average_rate; G2:G4=A,B,C; H2 `=AVERAGEIFS($E$2:$E$10,$A$2:$A$10,G2)`; fill down.
In J1:M1 enter Month, Total_unemployed, Total_labour_force, Weighted_rate; J2:J4=Jan,Feb,Mar. K2 `=SUMIFS($C$2:$C$10,$B$2:$B$10,J2)`; L2 `=SUMIFS($D$2:$D$10,$B$2:$B$10,J2)`; M2 `=K2/L2`; fill down. Add N2 `=AVERAGEIFS($E$2:$E$10,$B$2:$B$10,J2)` for unweighted mean.
Insert line chart for monthly weighted rate and a horizontal bar chart for region averages. For real data use Data > Get Data > From Web where supported, inspect types, download date and source definitions. Do not automatically refresh a teaching dataset.''',
'''January weighted rate 3,200/45,000 = 7.11%; equal-region mean (6%+8%+4%)/3 = 6%. February 2,900/45,000 = 6.44%; March 2,550/45,000 = 5.67%. Mean region rates A 5.50%, B 7%, C 4.67%.''',
'''The combined rate declines across these three months, and B has the highest average rate. The two weighting conventions produce different trends because larger regions contribute more to the combined labour force. No real geography or current unemployment claim is made: these are invented data.''',
'''A mean of state rates is not the national rate unless the intended weighting is equal-state.
Monthly changes may reflect seasonality, revisions or sampling variability.
Three months are not enough to infer long-term trends.
Respect time-series dependence and compare definitions across regions.''',
'''Calculate March's equal-region mean.
Why do weighted and unweighted January rates differ?
Identify four metadata fields to record for real secondary data.''',
'''1. (5%+6%+5%)/3 = 5.33%. 2. Region B has a bigger labour force and a higher rate. 3. Source URL, retrieval date, period, geography, unit, methodology or revision/version.''',
'''Document source and measurement definitions.
Aggregate numerators and denominators when computing combined rates.
Use charts to describe patterns, not to establish causes.''',
'Weighted and equal-region monthly rates compared.',('Monthly rate: weighting matters','Month','Unemployment rate (%)',['Jan','Feb','Mar'],[('Weighted',[3200/45000*100,2900/45000*100,2550/45000*100]),('Equal region',[6,(5.5+7+5)/3,(5+6+5)/3])],'line'))

# Consumer profile practice dataset: deterministic 500 simulated events.
rng=np.random.default_rng(2026)
events=[]
from datetime import datetime,timedelta
for i in range(500):
    dt=datetime(2025,1,1)+timedelta(days=int(rng.integers(0,365)),hours=int(rng.choice([7,12,15,19,21,23],p=[.06,.10,.10,.30,.32,.12])),minutes=int(rng.integers(0,60)))
    dur=int(rng.choice([7,20,40,80,140],p=[.08,.18,.35,.32,.07]))
    device=str(rng.choice(['TV','Laptop','Mobile'],p=[.60,.22,.18]))
    events.append([i+1,dt.strftime('%Y-%m-%d %H:%M:%S'),dur,device])
devcounts=[sum(r[3]==d for r in events) for d in ['TV','Laptop','Mobile']]
chapter(20,'consumer-profile','Behavioural profiling: streaming viewing dashboard','Paper-inspired: final project; 500 synthetic observations',
'How can time-stamped behaviours become a meaningful customer profile?',
'''Transform date/time and duration fields into usable variables.
Summarise 500 events by month, weekday, time band, duration and device.
Compare weekday/weekend behaviour and construct an evidence-based profile.
Distinguish observation from motivation and protect privacy.''',
'''A platform's event log can show what was watched, when, on which device and for how long. It cannot directly tell us why. Use synthetic data rather than exposing personal viewing histories. Here one row is a viewing event from a hypothetical profile; 500 events do not represent 500 independent customers.''',
'''Count events by category, and use share = category events / total relevant events. Time bands should be mutually exclusive and exhaustive. A duration in Excel time units represents a fraction of a day; multiply by 1,440 to convert to minutes. The dataset already provides minutes and local timestamp, so no conversion is required. If using UTC data, convert using the correct date-specific time-zone offset (including daylight saving); never blindly add a calendar day.''',
['Event','Local_start','Duration_minutes','Device'],events,
'''Import Local_start as a date-time; if text, use Data > Text to Columns or parse ISO timestamp with DATEVALUE/ TIMEVALUE. Verify a known timestamp. E1 Month: `=TEXT(B2,"mmmm")`; F1 Weekday: `=TEXT(B2,"dddd")`; G1 Hour: `=HOUR(B2)`.
H1 Time_band: `=IF(G2<4,"00–04",IF(G2<8,"04–08",IF(G2<12,"08–12",IF(G2<16,"12–16",IF(G2<20,"16–20","20–24")))))`. I1 Duration_band: `=IF(C2<10,"0–<10",IF(C2<30,"10–<30",IF(C2<60,"30–<60",IF(C2<120,"60–<120","120+"))))`.
J1 Day_type: `=IF(WEEKDAY(B2,2)>=6,"Weekend","Weekday")`; use Monday–Friday vs Saturday–Sunday (different from the source's Friday-inclusive definition; state it explicitly). Fill E:J through row 501.
Build five PivotTables (Month/Weekday/Time_band/Duration_band/Device in Rows, Count of Event in Values); add Day_type as Filter. Alternatively use COUNTIF and COUNTIFS. Arrange categories chronologically; add sum of Duration_minutes if comparing time rather than frequency.
Create five clear charts and compare subsets. Use bars for ordered categories and a pie chart only for a few mutually exclusive device categories. Report each subset's count and denominator.''',
f'''The dataset contains 500 events. Device counts: TV {devcounts[0]}, Laptop {devcounts[1]}, Mobile {devcounts[2]} (sum 500). Total viewing time is {sum(r[2] for r in events):,} minutes. Validate every grouping by reconciling its event counts to 500, or the size of the chosen filtered subset.''',
'''The figure describes device usage by **events**. The dashboard should also calculate device minutes, because event counts and time share need not agree. Write a profile distinguishing observations (e.g., television is frequently used) from hypotheses (e.g., shared household viewing could explain some behaviour, but is not measured).''',
'''Do not infer demographic characteristics, intentions or sensitive traits from viewing events.
A single profile cannot represent a population, and event observations are dependent.
Privacy, informed consent and data minimisation are necessary when using actual logs.
Counts and durations measure different behaviours; avoid confusing them.''',
'''Create a weekday versus weekend comparison of viewing events and average duration.
Verify that all duration bands sum to 500.
Write three defensible marketing hypotheses and explain what additional data would test them.''',
f'''Device totals are {devcounts}. Weekend count = {sum(datetime.fromisoformat(r[1]).weekday()>=5 for r in events)}; weekday = {sum(datetime.fromisoformat(r[1]).weekday()<5 for r in events)}. Duration categories in increasing order contain {[(v,sum(r[2]==v for r in events)) for v in [7,20,40,80,140]]}. Possible hypotheses include device-specific recommendation formats, time-of-day messaging preferences or differences in preferred session lengths; test these rather than claiming they are known.''',
'''Transform timestamps, then reconcile categorised counts.
Compare equal definitions and appropriate denominators.
Create actionable hypotheses without claiming hidden motivations.''',
'Share of viewing events across three devices.',('Viewing activity by device','','',['TV','Laptop','Mobile'],[('Events',devcounts)],'pie'),
extra='**Capstone deliverable:** submit the Excel workbook with the raw-data copy, calculation sheet, five charts, weekday/weekend comparisons, and a one-page evidence-based interpretation. Include a note on synthetic data and a reproducibility checklist.')

# PART VI — extensions to the paper
chapter(21,'cac','Customer acquisition cost (CAC)','Extension: acquisition efficiency',
'How much does it cost to acquire one new customer?',
'''Define acquisition and distinguish CAC from advertising CPA.
Calculate channel-specific and blended CAC.
Compare CAC with contribution-based customer value using aligned periods.''',
'''Acquisition cost includes the costs of bringing new customers into a defined customer relationship. Marketing spend is sometimes only one part of that cost: sales staff, agency fees, incentives or tools may matter. The choice of cost scope should be explicit. A lead or repeat order is not automatically a newly acquired customer.''',
'''CAC = relevant acquisition expenditures / new customers acquired. Blended CAC = sum of expenditures / sum of new customers (not mean of channel CACs). CLV:CAC may be useful when the numerator is lifetime contribution **before** subtracting CAC, and the horizon and cost basis are aligned.''',
['Channel','Ad_spend','Sales_and_other_acq','New_customers'],[['Search',2000,1000,100],['Social',1200,600,30],['Referral',500,500,25]],
'''E1 Total_acq_cost: `=B2+C2`; F1 CAC: `=IF(D2>0,E2/D2,"")`; fill down.
In D5 total new customers, E5 total cost. F5 `=IF(D5>0,E5/D5,"")`. Compare to `=AVERAGE(F2:F4)` so students see the weighting difference.
Create a column chart of CAC by channel. Display customer counts or include them in a companion table. Compare acquisition costs to expected contribution and customer quality by cohort.''',
'''Search $30 CAC (100 customers), Social $60 (30), Referral $40 (25). Blended CAC $5,800/155 = $37.42. Unweighted mean channel CAC = $43.33.''',
'''Search has the lowest observed CAC, but a cheaper customer may also be less valuable. Differences can arise from targeting, demand, customer quality, timing and attribution. A channel's next marginal acquisition may cost more than its historical average.''',
'''Define new customers and deduplicate across channels.
Align spend and acquisition windows; pay attention to lag.
Attribution and incrementality are distinct.
When acquisitions are zero, CAC is undefined; report costs and acquisition count.''',
'''If social acquires 45 customers at unchanged cost, compute CAC.
Why not average channel-level CACs?
What additional metric would help assess whether the cheapest channel is best?''',
'''1. $1,800/45 = $40. 2. The blended result weights channels by customers. 3. Cohort contribution or CLV, retention, and incremental acquisitions.''',
'''Specify scope and acquisition event.
Aggregate cost and customer volumes correctly.
Compare value and cost, not cost alone.''',
'Observed acquisition cost per new customer across channels.',('Channel customer acquisition cost','Channel','CAC ($)',['Search','Social','Referral'],[('CAC',[30,60,40])],'bar'))

chapter(22,'retention-churn','Customer retention and churn rates','Extension: customer relationship dynamics',
'What proportion of customers remain active across a defined period?',
'''Distinguish retention, churn and net customer growth.
Calculate opening-cohort retention and churn.
Track survival over repeated periods and recognise cohort effects.''',
'''Retention captures continued activity among customers at risk of leaving; churn captures lost relationships. Adding new customers can hide high churn in end-of-month totals. Define active, contracted, cancelled, lapsed and reactivated consistently. In a non-contractual setting, inactivity must be operationalised using a window.''',
'''For an opening cohort with no reactivation, retention = retained opening customers / opening customers; churn = lost opening customers / opening customers; retention + churn = 1. End customers = opening − lost + new (plus separately defined reactivations). Constant churn h implies survival after k transitions = (1−h)^k.''',
['Month','Opening','Lost_opening_customers','New_customers'],[['Jan',1000,50,120],['Feb',1070,64,100],['Mar',1106,55,80]],
'''E1 Retained; E2 `=B2-C2`. F1 Churn; F2 `=IF(B2>0,C2/B2,"")`; G1 Retention: `=IF(B2>0,E2/B2,"")`; H1 End: `=E2+D2`. Fill through row 4.
In I2 `=IF(B3=H2,"OK","Investigate")`; fill only to I3 to check opening/closing reconciliation.
In K1:L1 write Month and Cohort_survival. K2=0, L2=1; K3=1, L3 `=L2*(1-$F$2)`; fill through month 12 while referencing the first month's churn assumption.
Chart survival percentages over time; do not multiply monthly churn by 12 to approximate annual churn for large rates.''',
'''January churn 5%, retention 95%, closing 1,070. February churn 64/1,070 ≈5.98%; closing 1,106. March churn 55/1,106 ≈4.97%; closing 1,131. Under constant 5% monthly churn, twelve transitions give 0.95^12 ≈54.04% survival and 45.96% cumulative churn.''',
'''Despite customer growth, the business loses existing customers each month. A survival curve compounds churn and highlights the importance of retention over longer horizons. It is not a prediction unless the constant churn assumption holds.''',
'''Customer churn is different from revenue churn; upgrades and downgrades matter.
New customers should not enter the opening-cohort retention denominator.
Different cohorts can have different survival curves.
Reactivation and observation windows change retention definitions.''',
'''At 10% monthly churn, what fraction remains after six transitions?
If opening=200, lost=20 and new=30, what are retention and closing count?
Why can total customer count rise while retention deteriorates?''',
'''1. 0.9^6 = 53.14%. 2. 90% retention; 210 closing. 3. Acquisitions may more than offset losses.''',
'''Use opening at-risk populations for retention and churn.
Separate acquisition, loss and reactivation.
Compound survival over time.''',
'Expected cohort survival under stable five-percent monthly churn.',('Opening cohort survival','Months since acquisition','Survival (%)',list(range(13)),[('Survival',[100*.95**k for k in range(13)])],'line'))

chapter(23,'break-even','Break-even and contribution analysis','Extension: minimum required sales volume',
'How many units must we sell to cover the costs included in our model?',
'''Distinguish fixed and variable costs.
Calculate contribution margin, break-even units and break-even revenue.
Build a profit-versus-volume chart and examine thresholds.''',
'''Break-even analysis finds the quantity at which modelled revenue equals total costs. It is an accounting threshold, not a demand forecast. It is particularly useful for evaluating capacity-constrained activities such as tours, ticketed experiences or events.''',
'''Unit contribution = price − variable cost per unit. Break-even quantity = fixed cost / unit contribution, assuming positive contribution and fixed costs in the relevant range. Round up for indivisible units using ROUNDUP. Break-even revenue = break-even units × price (or fixed cost / contribution margin ratio for continuous volume). Profit = units × unit contribution − fixed cost.''',
['Price_per_unit','Variable_cost_unit','Fixed_cost'],[[80,30,5000]],
'''D1 Unit_contribution: `=A2-B2`; E1 BE_units: `=IF(D2>0,ROUNDUP(C2/D2,0),"")`; F1 BE_revenue: `=IF(ISNUMBER(E2),E2*A2,"")`.
In H1:K1 enter Units, Revenue, Cost, Profit; H2=0, H3=H2+25; fill to 200.
I2 `=H2*$A$2`; J2 `=$C$2+H2*$B$2`; K2 `=I2-J2`; fill down.
Insert line chart of revenue and total cost against Units; add a break-even marker. Alternatively plot Profit and horizontal zero line. Change fixed cost and price separately.''',
'''Unit contribution $50, break-even 100 units, break-even revenue $8,000. At 150 units profit = $2,500; at 80 units loss = $1,000. To reach target profit $2,000, required units = (5,000+2,000)/50 = 140.''',
'''Revenue starts at zero; total cost starts at fixed cost. Their crossing identifies break-even. Above it, each additional unit contributes $50 under assumptions. If unit contribution is non-positive and fixed cost positive, additional sales cannot reach break-even.''',
'''Assumes constant price, variable cost and fixed costs over the volume range.
For multiple products, product mix must be specified.
The threshold may be infeasible given demand or capacity.
Do not equate break-even with optimal price or strategic desirability.''',
'''If prices fall to $70, calculate new break-even units.
What if unit variable cost rises to $85 at original price?
At original assumptions, what profit at 120 sales?''',
'''1. 5,000/40=125 units. 2. Unit contribution negative; no positive-volume break-even. 3. $1,000.''',
'''Find unit contribution first.
Describe break-even as a conditional threshold.
Check denominator and capacity constraints.''',
'Break-even occurs where sales revenue and total costs intersect at 100 units.',('Illustrative break-even analysis','Units sold','Dollars',list(range(0,201,25)),[('Revenue',[80*q for q in range(0,201,25)]),('Total costs',[5000+30*q for q in range(0,201,25)])],'line'))

chapter(24,'elasticity','Price elasticity of demand','Extension: consumer price sensitivity; related to Exercise 9',
'How responsive is quantity demanded to a change in price?',
'''Compute signed price elasticity using midpoint percentages.
Distinguish elastic, unit elastic and inelastic demand.
Explain revenue implications and why observational elasticity is not necessarily causal.''',
'''Price elasticity summarises the relative responsiveness of quantity demanded to price. For standard downward-sloping demand, elasticity is negative. Its absolute magnitude describes sensitivity: more than one is elastic, less than one inelastic. Elasticity depends on the period, product category, substitutes, consumers and range of prices.''',
'''Midpoint (arc) elasticity: E = [(Q₂−Q₁)/((Q₂+Q₁)/2)] ÷ [(P₂−P₁)/((P₂+P₁)/2)]. The midpoint method avoids different values when reversing the two points. Point elasticity is (dQ/dP) × (P/Q) for a differentiable demand curve. The simple two-point calculation does not hold other determinants of demand constant by itself.''',
['Scenario','Price','Units'],[['Original',100,1000],['Higher price',120,800]],
'''D1 Revenue; D2 `=B2*C2`; copy to D3. In F2 compute midpoint quantity change `=(C3-C2)/AVERAGE(C2:C3)`; F3 midpoint price change `=(B3-B2)/AVERAGE(B2:B3)`.
F4 `=IF(F3<>0,F2/F3,"")`. Format F2:F3 as percentage, F4 as number (signed elasticity).
Build a scatterplot with quantity on the horizontal axis and price on the vertical axis, as in standard economics. Label the two observed points. Compare revenue D2:D3 separately.''',
'''Quantity change −22.22%, price change +18.18%; arc elasticity ≈ −1.22 (elastic). Revenue falls from $100,000 to $96,000. The observed revenue response is consistent with elastic demand over these points, under these assumptions.''',
'''The demand movement implies a relatively strong quantity response. A decrease in price could increase revenue on an elastic portion of a stable demand curve; this does not necessarily increase profit. Distinguish a movement along a demand curve caused by price from a shift due to other drivers.''',
'''Promotions, distribution and seasonality may co-vary with price.
Two observations are not a reliable causal estimate.
Demand elasticity varies across prices, segments and periods.
Profit consequences also depend on contribution margins.''',
'''Compute midpoint elasticity from price $10, quantity 100 to price $11, quantity 95.
Would a magnitude of 0.5 be elastic or inelastic?
Why might demand rise despite a price increase in observational data?''',
'''1. ((95−100)/97.5)/((11−10)/10.5) ≈ −0.54. 2. Inelastic. 3. Seasonality, promotion, quality improvements or changing demand could shift the demand curve.''',
'''Use midpoint changes for two-point elasticity.
Interpret sign and magnitude separately.
Causal price responses require a credible design.''',
'The observed price–quantity pair moves from 1,000 units at $100 to 800 at $120.',('Illustrative price and quantity observations','Quantity demanded','Price ($)',[800,1000],[('Price',[120,100])],'line'))

chapter(25,'cagr','Compound annual growth rate (CAGR)','Extension: multi-period growth',
'What constant annual growth rate connects the first and last observed values?',
'''Calculate CAGR using the number of elapsed periods.
Distinguish compound growth from arithmetic mean annual growth.
Interpret CAGR alongside the actual trajectory.''',
'''CAGR expresses a smooth constant annual growth rate that would turn the starting value into the ending value. It is a summary of endpoints, not the path or a forecast. A volatile business can have the same CAGR as a steady business.''',
'''CAGR = (ending / starting)^(1/n) − 1, where n is the number of elapsed years. Starting and ending values should be positive for the usual conventional interpretation. From 2022 to 2026 there are four elapsed years, not five observations.''',
['Year','Sales'],[[2022,100000],[2023,80000],[2024,140000],[2025,125000],[2026,160000]],
'''C1 Annual_growth; leave C2 blank as there is no prior year. C3 `=IF(B2>0,B3/B2-1,"")`; fill to C6.
E1 CAGR; E2 `=IF(AND(B2>0,B6>0,A6>A2),(B6/B2)^(1/(A6-A2))-1,"")`.
D1 Smooth_path; D2 `=$B$2*(1+$E$2)^(A2-$A$2)`; fill down.
Compare E2 with `=AVERAGE(C3:C6)`. Plot actual sales and smooth equivalent on a line chart. Format rates as percentages.''',
f'''CAGR = (160,000/100,000)^(1/4)−1 = {(1.6**.25-1)*100:.2f}%. Actual annual growth rates are −20%, +75%, −10.71% and +28%. Their arithmetic mean is about 18.07%, not the CAGR.''',
'''The smooth growth line ends exactly at the observed final value but hides the substantial drawdown and recovery. CAGR is useful for endpoint comparison over aligned periods, but not for describing year-to-year volatility or predicting the next year.''',
'''Do not use standard CAGR for zero or negative baselines without a defensible alternative.
CAGR ignores intermediate fluctuations and cash flows.
Compare identical elapsed periods and units, including currency and inflation conventions.
Avoid treating historical growth as guaranteed future growth.''',
'''Starting sales $50,000 reach $72,000 in two years. Calculate CAGR.
If CAGR is 10% for three years on $100,000, what is final sales?
What additional summary describes risk/volatility?''',
'''1. (72/50)^(.5)−1 = 20%. 2. $133,100. 3. Year-by-year growth, standard deviation, maximum decline or a full time series.''',
'''Count elapsed years correctly.
CAGR connects endpoints by compounding.
Always show actual time-series patterns.''',
'The smoothed CAGR path hides substantial variation in actual annual sales.',('Actual sales versus equivalent constant growth','Year','Sales ($)',[2022,2023,2024,2025,2026],[('Actual',[100000,80000,140000,125000,160000]),('CAGR path',[100000*1.6**(i/4) for i in range(5)])],'line'))

chapter(26,'penetration','Market penetration and adoption','Extension: adoption within a potential market',
'What share of eligible consumers have adopted our product or the product category?',
'''Define market potential and eligible population.
Calculate penetration, distinguish share and penetration, and identify headroom.
Compare geographic or segment penetration without conflating denominators.''',
'''Penetration assesses how much of the potential customer population has adopted. Market share instead compares sales within a defined realised market. The same brand can have high share of a small emerging category but low penetration among eligible consumers. Adoption should be measured using a stated time window and unique people or households.''',
'''Brand penetration = unique brand buyers / eligible target customers. Category penetration = unique category buyers / eligible target customers. Remaining potential = eligible customers − adopters under the chosen definition, not a guarantee of future demand.''',
['Region','Eligible_households','Category_buyers','Brand_buyers'],[['Metro',50000,20000,8000],['Regional',20000,5000,3000],['Coastal',10000,2000,1000]],
'''E1 Category_penetration: `=IF(B2>0,C2/B2,"")`; F1 Brand_penetration: `=IF(B2>0,D2/B2,"")`; G1 Remaining_brand: `=B2-D2`; H1 Brand_share_of_category_buyers: `=IF(C2>0,D2/C2,"")`. Fill down.
Check D≤C≤B if category and brand use nested household definitions. Aggregate via summed counts only if regions are mutually exclusive.
Insert clustered column chart of category and brand penetration; format percentages.''',
'''Metro category 40%, brand 16%; Regional 25%, brand 15%; Coastal 20%, brand 10%. Across regions brand penetration = 12,000/80,000 = 15%; category penetration = 27,000/80,000 = 33.75%. Regional brand share among category buyers 60%, not the same as 15% brand penetration.''',
'''Regional reaches a smaller proportion of the whole eligible market than Metro but has a higher share among category buyers. Potential headroom is the count of non-buyers given eligibility, not a demand forecast.''',
'''Define eligibility and deduplicate unique buyers.
The addressable population can change with distribution, access and pricing.
Multi-brand buying means buyer shares across brands may sum above 100%.
Do not confuse buyer share with unit or revenue market share.''',
'''What is Coastal's remaining eligible brand non-buyer count?
Compute Metro brand share among category buyers.
Explain a high market share with low penetration.''',
'''1. 9,000. 2. 8,000/20,000 = 40%. 3. The category itself may have low adoption among the target population.''',
'''State the eligible denominator and observation window.
Use unique adoption measures and distinguish buyer share.
Remaining potential is not necessarily attainable.''',
'Category and brand penetration have different meanings.',('Market penetration by region','Region','Eligible households (%)',['Metro','Regional','Coastal'],[('Category',[40,25,20]),('Brand',[16,15,10])],'bar'))

chapter(27,'csat-nps','Customer satisfaction and Net Promoter Score','Extension: customer experience metrics',
'How can we summarise customer feedback without concealing its distribution?',
'''Calculate mean satisfaction, top-box proportions and NPS.
Correctly classify NPS promoters, passives and detractors.
Report denominators, response distributions and limitations.''',
'''Satisfaction assesses an experience using a specified question and scale. CSAT can be operationalised as a top-box or top-two-box proportion if stated in advance. NPS asks likelihood of recommendation from 0–10 and subtracts the detractor percentage from the promoter percentage. They measure different constructs; recommendation intention is not observed word of mouth.''',
'''CSAT (here 4 or 5 on a 1–5 scale) = count of scores ≥4 / valid responses. NPS = 100 × (number of 9–10 responses − number of 0–6 responses) / number of valid 0–10 responses. Scores 7–8 are passives and remain in the denominator. The NPS range is −100 to +100 points (not percent).''',
['Respondent','Satisfaction_1to5','Recommend_0to10'],[[i+1,s,r] for i,(s,r) in enumerate([(5,10),(4,9),(5,9),(3,8),(4,7),(2,5),(1,2),(5,10),(4,8),(3,6)])],
'''D1 NPS_group: `=IF(C2="","Missing",IF(OR(C2<0,C2>10),"Invalid",IF(C2>=9,"Promoter",IF(C2>=7,"Passive","Detractor"))))`; fill down. Check scales and valid responses first.
F2 `=AVERAGE(B2:B11)`; F3 `=COUNTIF(B2:B11,">=4")/COUNT(B2:B11)` (valid range verified); F4 `=100*(COUNTIF(D2:D11,"Promoter")-COUNTIF(D2:D11,"Detractor"))/(COUNTIF(D2:D11,"Promoter")+COUNTIF(D2:D11,"Passive")+COUNTIF(D2:D11,"Detractor"))`.
Use COUNTIF to count each group and build a 100% stacked or ordinary bar chart for promoter/passive/detractor composition. Show n and the original distribution if comparing groups.''',
'''Mean satisfaction = 3.6/5. Top-two-box CSAT = 6/10 = 60%. Promoters 4, passives 3, detractors 3; NPS = 100×(4−3)/10 = +10 points. Sample size is ten valid responses.''',
'''NPS +10 indicates 10 percentage points more promoters than detractors, not that 10% of customers are loyal. Two groups with equal NPS may have different proportions of passives. Small samples and response bias can make metrics unstable.''',
'''Do not silently change scale or top-box cutoffs; compare consistent instruments.
Non-response, survey timing and sample composition can bias results.
Do not equate recommendation intention with actual behaviour.
Report distributions and uncertainty; avoid universal benchmarks across unrelated industries.''',
'''A group has 50 promoters, 20 passives, 30 detractors. What is NPS?
What if all respondents are passive?
Explain why mean satisfaction and NPS can move differently.''',
'''1. +20 points. 2. 0 points, but this differs from an even split of promoters and detractors. 3. Different questions and transformations measure different aspects of experience.''',
'''Define the question, scale, valid denominator and cutoffs.
Classify all valid NPS respondents, including passives.
Report counts and distributions alongside summaries.''',
'Composition of recommendation ratings in the illustrative survey.',('NPS classification (10 valid responses)','Group','Respondents',['Detractors','Passives','Promoters'],[('Count',[3,3,4])],'bar'))

chapter(28,'rfm','RFM customer segmentation','Extension: recency, frequency and monetary value',
'How can transaction histories support descriptive customer segmentation?',
'''Compute RFM from transaction records at a common snapshot date.
Choose scores with stated thresholds and correct direction.
Interpret segments and avoid treating RFM as a causal or lifetime-value model.''',
'''Recency measures how recently someone purchased, frequency how often they purchased in a defined observation period, monetary value how much they spent (or contributed, if costs are available). RFM is a practical descriptive segmentation method. Its scores are relative to a dataset and arbitrary scoring rules. The unit of scoring is a customer, not a transaction.''',
'''R = snapshot date − most recent purchase date (days; lower is better for typical engagement). F = number of distinct eligible transactions. M = sum of transaction spend. Here we use scores 1–3: recency ≤30 days=3, ≤90=2, otherwise 1; frequency ≥3=3, 2=2, otherwise 1; monetary ≥$200=3, ≥$100=2, otherwise 1. These illustrative thresholds are not universal.''',
['Transaction','Customer','Date','Value'],[['T01','C1','2026-11-20',80],['T02','C1','2026-12-01',70],['T03','C1','2026-12-15',90],['T04','C2','2026-09-15',100],['T05','C2','2026-10-20',90],['T06','C3','2026-12-12',40],['T07','C4','2026-06-05',150],['T08','C4','2026-08-15',180],['T09','C4','2026-09-01',100]],
'''Verify Date cells are recognised as Excel dates. Set K1 Snapshot, K2 `=DATE(2026,12,31)` (fixed illustrative snapshot).
Create F1:J1 Customer, Last_purchase, Recency, Frequency, Monetary; F2:F5 C1–C4. G2 `=MAXIFS($C$2:$C$10,$B$2:$B$10,F2,$C$2:$C$10,"<="&$K$2)`. If MAXIFS is unavailable use a PivotTable with max of Date.
H2 `=$K$2-G2`; I2 `=COUNTIFS($B$2:$B$10,F2,$C$2:$C$10,"<="&$K$2)`; J2 `=SUMIFS($D$2:$D$10,$B$2:$B$10,F2,$C$2:$C$10,"<="&$K$2)`; copy down.
L1:N1 R_score,F_score,M_score; L2 `=IF(H2<=30,3,IF(H2<=90,2,1))`; M2 `=IF(I2>=3,3,IF(I2=2,2,1))`; N2 `=IF(J2>=200,3,IF(J2>=100,2,1))`. O2 `=L2&M2&N2`; fill down.
Use a heatmap via conditional formatting or a scatterplot F vs M with recency labels. Segment only after confirming unique transaction IDs and no future transactions.''',
'''C1 recency 16 days, F=3, M=$240 → 333. C2 72 days, F=2, M=$190 → 222. C3 19 days, F=1, M=$40 → 311. C4 121 days, F=3, M=$430 → 133. C4 is historically valuable but not recently active.''',
'''Compare C1 (recent, frequent, high spend) with C4 (lapsed, historically high spend). C3 is recent but has little purchase history. These are descriptive segments, not fixed psychological traits. Use research or experiments to test whether differentiated messaging actually improves retention.''',
'''A short observation window undercounts established histories; align tenure where appropriate.
Recency depends on purchase cycle, so infrequently purchased products need different thresholds.
Scores are sensitive to thresholds, ties and future look-ahead.
Monetary spend does not equal profit, and RFM is not CLV.''',
'''What segment code does a customer with recency 10, frequency 1 and $230 receive?
Which example has high historical spend but weak recency?
Why should rescoring on future purchases be avoided when evaluating past campaigns?''',
'''1. 313. 2. C4. 3. It leaks information unavailable at the time of the decision.''',
'''Aggregate transactions to a customer snapshot.
State recency direction and thresholds.
Use segments for hypotheses, not universal predictions.''',
'RFM score heatmap with scores 1–3.')
fig,ax=plt.subplots(figsize=(7,4.6),layout='constrained'); mat=np.array([[3,3,3],[2,2,2],[3,1,1],[1,3,3]])
im=ax.imshow(mat,vmin=1,vmax=3,cmap='YlGnBu');ax.set(xticks=range(3),xticklabels=['Recency','Frequency','Monetary'],yticks=range(4),yticklabels=['C1','C2','C3','C4'],title='Illustrative RFM scores (higher = stronger)');ax.grid(False)
for i in range(4):
    for j in range(3): ax.text(j,i,str(mat[i,j]),ha='center',va='center',fontweight='bold',color='white' if mat[i,j]==3 else '#172333')
fig.colorbar(im,ax=ax,ticks=[1,2,3],shrink=.7,label='Score');savefig(fig,28)

chapter(29,'cohort-analysis','Cohort analysis and retention heatmaps','Extension: compare behavioural change across acquisition groups; related to Exercise 7',
'Are customers acquired in different periods behaving differently as they age?',
'''Define cohort and tenure rather than calendar periods alone.
Calculate retention by cohort-age and use a triangular heatmap.
Distinguish zero activity from not-yet-observed periods and compare equivalent tenure.''',
'''A cohort groups users sharing a starting event, such as first purchase or signup month. Comparing cohorts at age 1, 2 or 3 months is more informative than comparing all calendar-month activity, because acquisition mix and customer age can change. Cohort retention can be contractual survival or periodic observed active use; define which one applies. The example assumes non-reactivating subscriptions.''',
'''Cohort retention at age k = active members at that age / original cohort size. Age 0 = 100% if all entrants count as active. Missing future periods are structurally unobserved, not zero churn or zero retention. Aggregate cohorts by summed active count / sum of eligible original cohort sizes.''',
['Cohort','Original_size','Age0','Age1','Age2','Age3','Age4'],[['Jan',100,100,80,70,60,55],['Feb',120,120,102,90,78,None],['Mar',80,80,72,65,None,None],['Apr',150,150,120,None,None,None],['May',110,110,None,None,None,None]],
'''In I1:M1 enter Age0_rate through Age4_rate. I2 `=IF(C2="","",IF($B2>0,C2/$B2,""))`; copy across to M2 and down to row 6 (unobserved cells remain blank).
Format as Percentage; apply conditional formatting colour scale to I2:M6 with fixed limits 0–1, leaving blanks uncoloured. Check no active count exceeds original size, and survival is nonincreasing in this scenario.
For age 1 overall, compute `=SUM(D2:D5)/SUM(B2:B5)`; include only observed cohorts. For general formula, use SUMIF(D2:D6,"<>",B2:B6) as denominator with SUM of observed active.
Chart retention by age for Jan–Apr only where observed; do not fill absent observations with zeros.''',
'''January age 2 = 70%, February age 2 = 75%, March age 2 = 81.25%. Age 1 pooled retention = (80+102+72+120)/(100+120+80+150) = 83.11%. May has no age-1 observation.''',
'''Newer cohorts appear to retain better at the same tenure in some comparisons, but changes in acquisition mix, onboarding, pricing or seasonality could explain patterns. Later columns have fewer observed cohorts; do not compare diagonal calendar observations as if tenure were constant.''',
'''Do not impute unobserved future periods as zero.
Cohort composition, eligibility and definitions can differ across time.
For noncontractual activity, users may return after inactivity, so rates can rise; this is not survival.
A descriptive pattern cannot establish that an onboarding change caused retention.''',
'''Calculate February age 3.
Compare March and January age 1.
Why is April age 3 blank and not 0%?''',
'''1. 78/120 = 65%. 2. 90% versus 80%. 3. The follow-up period has not yet occurred in the observation window.''',
'''Align by time since acquisition.
Use original cohort denominators and distinguish missing from zero.
Compare retention with product, pricing and acquisition context.''',
'Cohort-age retention heatmap; grey squares are not yet observed.')
mat=np.array([[1,.8,.7,.6,.55],[1,.85,.75,.65,np.nan],[1,.9,.8125,np.nan,np.nan],[1,.8,np.nan,np.nan,np.nan],[1,np.nan,np.nan,np.nan,np.nan]])
fig,ax=plt.subplots(figsize=(8.8,5),layout='constrained'); cmap=plt.cm.YlGnBu.copy();cmap.set_bad('#E6E9ED');im=ax.imshow(mat,vmin=0,vmax=1,cmap=cmap,aspect='auto')
ax.set(xticks=range(5),xticklabels=[f'Age {i}' for i in range(5)],yticks=range(5),yticklabels=['Jan','Feb','Mar','Apr','May'],title='Retention by acquisition cohort');ax.grid(False)
for i in range(5):
    for j in range(5):
        if np.isfinite(mat[i,j]): ax.text(j,i,f'{mat[i,j]:.0%}',ha='center',va='center',fontweight='bold',color='white' if mat[i,j]>.65 else '#172333')
fig.colorbar(im,ax=ax,shrink=.8,label='Retention'); savefig(fig,29)

chapter(30,'dashboard','Marketing dashboards and metric systems','Extension: integrated decision support',
'How can a small set of coordinated metrics support ongoing marketing decisions?',
'''Choose metrics aligned with a decision and define each one.
Create a transparent dashboard from underlying data and formulas.
Use thresholds, comparisons and appropriate weighting.
Avoid vanity metrics and confusing aggregation.''',
'''A dashboard is a decision interface, not a collection of decorative charts. Define its audience, action cadence and key questions first. A good dashboard links outcomes (profit, retention) to operational indicators (traffic, conversion, costs). Maintain a metric dictionary, raw data, calculated table and summary. Use consistent period, units and source refresh dates.''',
'''Useful metrics include revenue, conversion = orders/eligible visits, CPA = spend/acquisitions, contribution = revenue−variable costs, ROI = (contribution−campaign spend)/campaign spend when outcomes are incremental. Compare actual with a meaningful target, prior period or baseline. An alert should signal an action or investigation rather than merely decorate a chart.''',
['Month','Visits','Orders','Revenue','Variable_cost','Campaign_spend','New_customers'],[['Jan',10000,300,24000,14400,5000,200],['Feb',11000,330,26400,15840,5200,220],['Mar',12000,300,24000,14400,6000,180]],
'''H1 Conversion: `=IF(B2>0,C2/B2,"")`; I1 CAC_proxy: `=IF(G2>0,F2/G2,"")`; J1 Contribution: `=D2-E2`; K1 Net_campaign_scenario: `=J2-F2`; L1 ROI_scenario: `=IF(F2>0,K2/F2,"")`. Fill down; campaign spend-only CAC is a proxy, and attributed revenue is not established incremental.
Create a Dashboard sheet. Link latest period values from the calculation table (not retyped numbers). Show period, units, and target (e.g. conversion ≥3%); use conditional formatting for below-target cells.
Show monthly revenue and conversion in separate charts; include new customers/CAC and cost contribution. Add a slicer to a PivotTable if using segment-level source data.
Add a reconciliation: total orders/visits across periods is `=SUM(C2:C4)/SUM(B2:B4)`; check counts and local data refresh. Document metric scope, source and update date.''',
'''March revenue $24,000, conversion 2.5%, CAC proxy $33.33, contribution $9,600, net campaign scenario $3,600. January conversion 3%, spend-based CAC proxy $25. Total conversion 930/33,000 = 2.82%. March trails illustrative conversion target of 3%.''',
'''More visits in March did not increase orders relative to February. Conversion declined, spend increased and new customers fell. The dashboard surfaces a question for investigation, not proof of a campaign failure. Examine acquisition channels, traffic mix, changes in landing pages and demand.''',
'''Do not mix attribution-based ROI with incremental ROI without labeling.
Avoid target lines without rationale and red/green-only encoding.
Data refresh lag and changing definitions can invalidate apparent trends.
More metrics are not necessarily better; include owners and actions.''',
'''Calculate February CAC proxy and conversion.
What is the pooled conversion across months?
Choose one metric you would investigate first and explain why.''',
'''1. $5,200/220 = $23.64, conversion 3%. 2. 2.82%. 3. E.g. conversion fell below target despite rising visits; investigate traffic mix or site changes before acting.''',
'''Define the decision, then select a compact set of metrics.
Connect dashboard figures to auditable calculations.
Interpret signals and document follow-up actions.''',
'Four complementary dashboard panels for the same three months.')
fig,axs=plt.subplots(2,2,figsize=(10,6),layout='constrained');months=['Jan','Feb','Mar']
for ax,title,y,unit,c in [(axs[0,0],'Revenue',[24000,26400,24000],'$','#176B87'),(axs[0,1],'Conversion',[3,3,2.5],'%','#499A83'),(axs[1,0],'Spend-only CAC',[25,5200/220,6000/180],'$','#E07A40'),(axs[1,1],'New customers',[200,220,180],'Customers','#64748B')]:
    ax.plot(months,y,marker='o',lw=2.5,color=c);ax.set(title=title,ylabel=unit);ax.set_ylim(0,max(y)*1.23)
    if title=='Conversion': ax.axhline(3,ls='--',color='#64748B',label='3% target');ax.legend(frameon=False)
fig.suptitle('Marketing performance dashboard — synthetic teaching data',fontweight='bold');savefig(fig,30)

# PART VII — inferential reasoning
xcor=[1,2,3,4,5,6,7,8,9,10]; ycor=[2.4,2.7,3.7,3.3,4.1,4.6,4.3,5.4,5.1,6]
r=float(np.corrcoef(xcor,ycor)[0,1])
chapter(31,'correlation','Correlation analysis','Extension: interpreting associations',
'Are two numerical variables associated, and what does the association mean?',
'''Calculate Pearson correlation and interpret sign and magnitude.
Use a scatterplot to identify outliers, nonlinearity and range restriction.
Distinguish Pearson and Spearman correlation and avoid causal interpretation.''',
'''Correlation measures the degree of association between two variables. Pearson correlation measures linear association on a scale from −1 to +1. Positive correlation means higher values tend to co-occur; negative means one tends to decrease as the other increases. A zero correlation does not establish independence; a curved relationship can have zero linear correlation.''',
'''Pearson r = covariance(X,Y)/(SD(X) × SD(Y)), using consistent sample definitions. In Excel `=CORREL(x_range,y_range)`. Spearman rank correlation applies Pearson correlation to ranked values (use RANK.AVG to handle tied observations). r² is proportion of variance explained by a simple linear regression with intercept, not percentage causation.''',
['Advertising_hours','Weekly_leads_hundreds'],list(map(list,zip(xcor,ycor))),
'''Check one row represents an independent observation and both measurements are available. Select A:B and insert Scatter (not a connected line chart).
D2 `=CORREL(A2:A11,B2:B11)`. D3 `=D2^2`.
C1 X_rank; C2 `=RANK.AVG(A2,$A$2:$A$11,1)`; E1 Y_rank; E2 `=RANK.AVG(B2,$B$2:$B$11,1)`; fill down. F2 `=CORREL(C2:C11,E2:E11)` for Spearman.
For an illustrative two-sided Pearson test under independent paired observations and usual bivariate-normal null assumptions: n=COUNT(A2:A11); t=r*SQRT((n-2)/(1-r^2)); p=`=T.DIST.2T(ABS(t_cell),n_cell-2)`. Test only with an appropriate sampling design and check missing pairs.''',
f'''Pearson r ≈ {r:.3f}; r² ≈ {r*r:.3f}. Spearman ≈ {stats.spearmanr(xcor,ycor).statistic:.3f}. With n=10, the conventional two-sided Pearson test p ≈ {stats.pearsonr(xcor,ycor).pvalue:.5f} under its assumptions. These are synthetic observations.''',
'''The points show a positive approximately linear association: observations with more advertising hours generally show more leads. This does not establish advertising caused the increase. An underlying demand trend, campaign targeting or other variables might drive both. In repeated weekly observations, time-series dependence would require a method that accounts for it.''',
'''Correlation is sensitive to influential observations, nonlinearity and measurement error.
No universally correct labels such as weak/strong apply in every context.
A significance test assumes a suitable sample and independence; clustered/repeated data violate that simple calculation.
A pooled association can differ from within-group associations.''',
'''What does r = −0.70 describe?
Can r equal 0 with a deterministic U-shaped pattern?
How would you investigate a possible common cause?''',
'''1. A negative linear association of magnitude 0.70. 2. Yes; linear correlation may cancel symmetric curvature. 3. Plot by time/group, measure confounders and use a research design or random intervention if causal inference is the goal.''',
'''Inspect scatterplots before reporting a coefficient.
Pearson measures linear and Spearman monotonic association.
Neither establishes causation.''',
'Advertising hours and leads exhibit an illustrative positive association.',('A positive association: inspect the scatterplot','Advertising hours','Leads (hundreds)',xcor,[('Observations',ycor)],'scatter'),
extra='**Reporting example:** “In this synthetic sample of ten observations, advertising hours and leads were positively associated (Pearson r ≈ %.2f). The descriptive result does not establish a causal effect.”'%r)

nA,nB,kA,kB=1000,1000,80,110
pa,pb=kA/nA,kB/nB;delta=pb-pa;pool=(kA+kB)/(nA+nB);se0=math.sqrt(pool*(1-pool)*(1/nA+1/nB));z=delta/se0;pv=2*stats.norm.sf(abs(z));se=math.sqrt(pa*(1-pa)/nA+pb*(1-pb)/nB);lo=delta-1.96*se;hi=delta+1.96*se
chapter(32,'ab-testing','A/B testing and differences in proportions','Extension: randomised experiments',
'Did a new landing page improve conversion compared with a randomly assigned control?',
'''Define units, randomisation, primary outcomes and estimands.
Calculate absolute lift, relative lift, confidence interval and two-proportion test.
Interpret evidence without overclaiming; identify threats to experiment validity.''',
'''A/B testing randomly allocates eligible units (e.g. unique users) to alternatives, then compares outcomes under a predefined protocol. Randomisation balances confounders in expectation, enabling a causal interpretation of the assignment contrast if implementation and measurement are valid. Plan the sample size and smallest meaningful effect before looking at outcomes; avoid repeated unadjusted significance testing and post-treatment exclusions.''',
'''Let pA=xA/nA and pB=xB/nB. Risk difference Δ=pB−pA; relative lift=Δ/pA. Approximate two-sided pooled z test for H₀:pA=pB uses pooled p=(xA+xB)/(nA+nB), SE₀=sqrt(p(1−p)(1/nA+1/nB)), z=Δ/SE₀. For an approximate unpooled 95% confidence interval for Δ, use SE=sqrt(pA(1−pA)/nA+pB(1−pB)/nB), Δ ± 1.96×SE. Adequate expected counts and independent outcomes are required; small samples may benefit from exact or score-based approaches.''',
['Group','Assigned_eligible_users','Converted_users'],[['A Control',nA,kA],['B Treatment',nB,kB]],
'''D1 Conversion; D2 `=C2/B2`; copy D3. In F2 enter `=D3-D2` (absolute difference), F3 `=IF(D2>0,F2/D2,"")` (relative lift).
F4 pooled p: `=SUM(C2:C3)/SUM(B2:B3)`; F5 pooled SE `=SQRT(F4*(1-F4)*(1/B2+1/B3))`; F6 z `=F2/F5`; F7 two-sided p `=2*(1-NORM.S.DIST(ABS(F6),TRUE))`.
F8 unpooled SE `=SQRT(D2*(1-D2)/B2+D3*(1-D3)/B3)`; F9 lower `=F2-NORM.S.INV(0.975)*F8`; F10 upper `=F2+NORM.S.INV(0.975)*F8`.
Format D2:D3,F2:F3,F9:F10 as percentage (absolute differences are percentage points when expressed ×100). Plot both conversion rates and separately plot the risk difference with its 95% interval. Preregister the stopping rule, primary metric, and planned analysis.''',
f'''Control 8%, treatment 11%; difference +3 percentage points, relative lift 37.5%. Pooled z ≈ {z:.3f}, two-sided p ≈ {pv:.4f}. Approximate 95% CI for difference: [{lo*100:.2f}, {hi*100:.2f}] percentage points. Point estimate implies 30 additional conversions per 1,000 assigned users if the effect transfers to comparable conditions.''',
'''The interval excludes zero under the test's assumptions, supporting evidence of a positive assignment effect. It still contains a range of effect sizes; compare that range to the meaningful effect and costs. It does not prove the probability of the hypothesis or guarantee future performance.''',
'''Unequal exposure, bots, sample ratio mismatch, spillover and repeated user observations can harm validity.
Analyze by assigned condition where appropriate (intention-to-treat), not a post hoc subgroup chosen by outcomes.
Peeking and multiple tests can inflate false positives; use a planned design.
Normal approximations may be poor near zero or with sparse counts.''',
'''Calculate conversion if group B instead records 90 conversions (keep group A unchanged).
What does a p-value of 0.02 mean under the null model?
Why is 37.5% relative lift not 37.5 percentage points?''',
'''1. 9% versus 8%, +1 percentage point, +12.5% relative. 2. Under the null model and assumptions, a test statistic at least as extreme as observed occurs with probability about 0.02. It is not the probability that the null is true. 3. Relative lift divides the 3-point change by the 8% baseline.''',
'''Randomisation supports causal assignment contrasts when properly implemented.
Report counts, effect size, uncertainty and test assumptions.
Decisions also depend on practical value and costs.''',
'Estimated conversion difference and approximate 95% interval, in percentage points.')
fig,ax=plt.subplots(figsize=(8.8,3.8),layout='constrained')
ax.errorbar(delta*100,0,xerr=[[100*(delta-lo)],[100*(hi-delta)]],fmt='o',ms=10,color=COL[0],capsize=6,lw=2.5)
ax.axvline(0,color='#64748B',ls='--');ax.set(xlim=(-1.5,7.0),ylim=(-.6,.6),yticks=[0],yticklabels=['B − A'],xlabel='Conversion difference (percentage points)',title='A/B test: estimate and 95% confidence interval');ax.grid(axis='x',alpha=.2)
ax.annotate(f'+{delta*100:.1f} pp [{lo*100:.2f}, {hi*100:.2f}]',(delta*100,.25),ha='center',fontweight='bold'); savefig(fig,32)

xr=np.arange(1,9,dtype=float);yr=np.array([13,14,19,19,23,25,26,30],dtype=float)
reg=stats.linregress(xr,yr); yhat=reg.intercept+reg.slope*xr;res=yr-yhat
chapter(33,'regression','Simple linear regression','Extension: relationships, coefficients and predictions',
'How can we describe and predict a numerical outcome from a numerical predictor?',
'''Distinguish outcome, predictor, fitted value and residual.
Estimate intercept, slope and R² in Excel.
Interpret regression output, residuals, uncertainty and extrapolation.
Distinguish prediction from causal effects and extend conceptually to multiple regression.''',
'''Regression fits a mathematical relationship. In simple linear regression, a line estimates the conditional mean outcome given a predictor. Ordinary least squares (OLS) chooses coefficients that minimise the sum of squared residuals. A fitted coefficient is an association under the model; causality requires assumptions and research design beyond fitting the line.''',
'''Model: Yᵢ=β₀+β₁Xᵢ+εᵢ. Fitted value Ŷ=b₀+b₁X; residual e=Y−Ŷ. Slope units: change in predicted outcome per one unit of X. R²=1−SSE/SST (with intercept). The intercept refers to X=0, possibly outside observed range. The usual standard errors and t-tests rely on appropriate independence and model assumptions; check residuals and unequal variance. Multiple regression includes additional predictors, and a slope describes conditional association holding included covariates fixed, not automatically a causal effect.''',
['Campaign_spend_thousands','Sales_thousands'],list(map(list,zip(xr.astype(int).tolist(),yr.astype(int).tolist()))),
'''E1 Slope; E2 `=SLOPE(B2:B9,A2:A9)`; F1 Intercept; F2 `=INTERCEPT(B2:B9,A2:A9)`; G1 R_squared; G2 `=RSQ(B2:B9,A2:A9)`.
C1 Predicted; C2 `=$F$2+$E$2*A2`; D1 Residual; D2 `=B2-C2`; copy through row 9. Compare `=SUM(D2:D9)` to zero (rounding tolerance).
H2 `=FORECAST.LINEAR(5,B2:B9,A2:A9)`. Verify against the fitted equation.
Select A:B; insert scatterplot, Add Trendline > Linear; display equation and R-squared. Create a separate residual-vs-fitted scatterplot (X=C, Y=D) with zero line.
Optional: enable Analysis ToolPak if available; Data > Data Analysis > Regression, Input Y range B1:B9, X range A1:A9, select Labels, new sheet, residuals. Inspect coefficients, standard errors, confidence intervals, R² and ANOVA. Do not select ranges with blank or different row counts.''',
f'''Slope {reg.slope:.3f}, intercept {reg.intercept:.3f}, R² {reg.rvalue**2:.3f}. With spend in thousands of dollars, an extra $1,000 of spend is associated with approximately ${reg.slope*1000:,.0f} higher predicted sales, not necessarily incremental revenue. Predicted sales at X=5 is ${(reg.intercept+5*reg.slope)*1000:,.0f}. Slope standard error ≈ {reg.stderr:.3f}; usual two-sided p ≈ {reg.pvalue:.5f} under model assumptions.''',
'''The fitted line summarises the observed association. Residuals are discrepancies between observed and modelled outcomes; systematic curves or increasing spread suggest model inadequacy. A high R² can coexist with omitted-variable bias, and does not guarantee prediction in new contexts. Distinguish confidence intervals for the mean from prediction intervals for a new observation.''',
'''Check functional form, independence, influential points and residual spread.
With repeated weekly observations, serial dependence can invalidate conventional standard errors.
Do not extrapolate far beyond the observed predictor range.
R² does not measure causality or guarantee out-of-sample accuracy.
Additional predictors may involve collinearity; controlling for consequences of the treatment can introduce bias.''',
'''Interpret slope in original dollar units.
What is residual when actual sales are 23 at X=5?
Why might a regression of advertising spend and sales be confounded?''',
f'''1. Associated change of ${reg.slope*1000:,.0f} sales per additional $1,000 in spend. 2. 23−({reg.intercept:.3f}+{reg.slope:.3f}×5) = {23-(reg.intercept+5*reg.slope):.3f} thousand dollars (using unrounded coefficients). 3. Season, expected demand or campaign targeting may affect both spend and sales.''',
'''Specify outcome/predictor and units.
Estimate, plot, inspect residuals and validate prediction.
Association is not automatically a causal effect.''',
'Scatterplot with OLS line and residual plot for the same observations.')
fig,axs=plt.subplots(1,2,figsize=(10.5,4.8),layout='constrained')
axs[0].scatter(xr,yr,s=60,color=COL[0]);axs[0].plot(xr,yhat,color=COL[1],lw=2,ls='--');axs[0].set(title='Observed versus fitted line',xlabel='Spend ($000s)',ylabel='Sales ($000s)')
axs[1].scatter(yhat,res,s=60,color=COL[0]);axs[1].axhline(0,ls='--',color='#64748B');axs[1].set(title='Residuals vs fitted values',xlabel='Fitted sales ($000s)',ylabel='Residual ($000s)');savefig(fig,33)

chapter(34,'significance','Statistical significance versus practical significance','Extension: evidence interpretation',
'Does a statistically detectable result matter for the decision?',
'''Distinguish p-values, confidence intervals and practical importance.
Specify a smallest effect of interest before analysis.
Use uncertainty and economic/consumer implications to contextualise effects.
Recognise that non-significance is not proof of no effect.''',
'''Statistical significance addresses compatibility of data with a null model under specified assumptions; practical significance addresses whether the likely effect matters in context. A tiny effect can be highly statistically detectable in a huge sample, while a meaningful effect with a wide interval may remain uncertain. Neither p-values nor confidence intervals independently determine whether a marketing intervention is worthwhile.''',
'''Suppose the primary outcome is conversion and the smallest practically worthwhile improvement is +2 percentage points, set in advance from costs and service implications. Compare the estimate and interval to zero and to this threshold. A frequentist 95% interval is constructed by a procedure with 95% coverage in repeated samples under assumptions, not a 95% posterior probability for this particular parameter. For an equivalence claim, specify a justified equivalence margin and use an appropriate equivalence test rather than merely obtaining p>0.05.''',
['Study','Estimate_pp','Lower95_pp','Upper95_pp'],[['Large sample, small effect',.3,.1,.5],['Imprecise promising effect',3.0,-.5,6.5],['Relevant positive effect',3.5,2.4,4.6],['Uncertain small estimate',.5,-.8,1.8]],
'''Put the smallest worthwhile effect (2) in F2 (units percentage points). Create E1 Interpretation; E2 `=IF(C2>$F$2,"CI above threshold",IF(D2<$F$2,"CI below threshold","CI overlaps threshold"))`; fill down. This is a descriptive decision aid, not a replacement for a planned test.
Add G1 Lower_error, H1 Upper_error; G2 `=B2-C2`; H2 `=D2-B2`; fill down. Insert scatter chart with estimates and study index; add custom horizontal error bars if available (use positive distances), or use a separate interval table. Add reference lines at 0 and +2.
For an economic illustration set incremental eligible users=10,000 and contribution per additional conversion=$30. 2 pp improvement yields 200 additional conversions, $6,000 gross incremental contribution before intervention cost. Compare a range implied by the CI and cost assumptions.''',
'''Study 1's interval is entirely above zero but well below the +2 pp threshold. Study 2's interval includes zero and effects well above the threshold, so useful effects remain possible but uncertain. Study 3's interval lies above both zero and +2. Study 4's interval falls below +2, though a formal equivalence conclusion would need a prespecified two-sided equivalence margin and appropriate test.''',
'''The figure conveys effect uncertainty and two reference points. A small p-value is not an effect size. The practical threshold is a substantive decision rule, not a universal number. The choice should account for implementation cost, audience size, customer impact and potential harms; consider uncertainty rather than relying on binary labels.''',
'''P-values do not give the probability the null hypothesis is true.
Non-significant findings do not prove equivalence or no effect.
Thresholds should be justified and not selected after seeing results.
Different outcomes may need different effect scales; relative effects can exaggerate very small baselines.''',
'''Which hypothetical study is statistically inconsistent with zero but below the practical threshold?
Which clearly exceeds the practical threshold across its interval?
If implementation costs $5,000, what conversion improvement would break even for 10,000 people and $30 per conversion?''',
'''1. Study 1. 2. Study 3. 3. 5,000/(10,000×30)=0.01667, or about 1.67 percentage points; a higher threshold may still be chosen to account for uncertainty and other costs.''',
'''Report effect estimates and interval estimates.
State the smallest effect of interest and its rationale.
Never use statistical significance alone as an action rule.''',
'Four hypothetical intervals, with reference lines at zero and +2 percentage points.')
fig,ax=plt.subplots(figsize=(10,4.6),layout='constrained')
labs=['Large sample, small effect','Imprecise promising effect','Relevant positive effect','Uncertain small estimate'];est=[.3,3,3.5,.5];lower=[.1,-.5,2.4,-.8];upper=[.5,6.5,4.6,1.8]
for i,(e,l,h) in enumerate(zip(est,lower,upper)): ax.errorbar(e,i,xerr=[[e-l],[h-e]],fmt='o',color=COL[i],capsize=5,ms=8,lw=2)
ax.axvline(0,color='#64748B',ls='--',label='Null (0)');ax.axvline(2,color='#C64F65',ls=':',lw=2,label='Smallest worthwhile (+2 pp)');ax.set(xlim=(-1.5,7),yticks=range(4),yticklabels=labs,xlabel='Conversion effect (percentage points)',title='Statistical detectability is not practical value');ax.invert_yaxis();ax.legend(frameon=False,loc='lower right');savefig(fig,34)

chapter(35,'misleading-charts','Misleading data visualisation and analytical communication','Extension: critical visual literacy',
'Can a technically accurate chart still mislead its reader?',
'''Recognise truncated bar axes, distorted areas, dual axes and cherry-picked periods.
Match chart type to analytical question; use accessible design.
Audit data labels, units, denominator, scales, missing data and uncertainty.
Rewrite an overstated claim into a defensible interpretation.''',
'''A visualisation encodes quantities through position, length, area, colour or shape. Problems occur when the visual encoding exaggerates or conceals the substantive difference. Accurate numerical labels alone do not guarantee that a graphic communicates proportionally. Marketing analytics should prioritise comparisons, readability and transparency rather than persuasion through distortion.''',
'''Bars encode length, so a zero baseline is normally essential. Line charts may use a focused nonzero vertical range when clearly labelled and analytically justified. Bubble area, not radius, should scale with the third variable. Use consistent scales and denominators between comparison groups, show uncertainty when it is material, and avoid 3D perspective for precise comparisons.''',
['Campaign','Conversion_pct','Eligible_visits'],[['A',48,1000],['B',50,1000]],
'''Enter the values as numeric percentage points (48 and 50). Select A:B; Insert > Column chart; label y-axis Conversion (%). Set axis minimum 0, maximum 100 to show proportions of a bounded rate.
Duplicate the chart deliberately for teaching; set axis minimum 47, maximum 51. Label this version “Misleading truncated bar axis”. Do not use it for a real report.
Compute D2 `=(B3-B2)` (difference in percentage points) and D3 `=(B3-B2)/B2` (relative change; format as percentage).
Audit charts from earlier chapters: correctly scaled bubbles, missing cohort cells, labelled secondary axes, dates, baseline, n and denominators. Replace a pie chart with many tiny slices using ordered bars.''',
'''Both charts show identical data. B is 2 percentage points higher than A (or 4.17% relative increase). With a truncated axis from 47, visible bar lengths appear 1 versus 3, creating the visual impression of a threefold difference. A zero-based chart depicts the actual proportional comparison.''',
'''Report the actual difference and limitations: “B had a 2-point higher observed conversion rate than A in this illustrative dataset.” Without assignment and uncertainty information, the visual cannot tell us whether the difference is causal or precise. A properly constructed line chart with a narrow range may be useful for trend detail, but the axis must be explicit.''',
'''Truncated bars, unequal scales and 3D effects can distort comparisons.
Cherry-picked periods, averaged percentages and hidden missingness can be as misleading as chart styling.
Red/green-only encoding is inaccessible to some readers; use labels and symbols.
Do not use a chart to imply certainty or causality beyond evidence.''',
'''Explain why the truncated chart exaggerates the difference.
Convert the difference to relative percentage growth.
List five checks before publishing a marketing figure.''',
'''1. Bar lengths represent 1 and 3 above the 47 baseline rather than 48 and 50 above zero. 2. 2/48=4.17%. 3. E.g. data/units, denominator, axis baseline, comparable scale, time period, clear labels, uncertainty, missingness and accessible contrast.''',
'''Choose visual encodings suited to the comparison.
Show units and full context; ensure proportionality and accessibility.
Use the figure to support a defensible claim, not exaggerate it.''',
'Identical conversion rates displayed with misleading truncated bars and a fair zero baseline.')
fig,axs=plt.subplots(1,2,figsize=(10,4.6),layout='constrained')
for ax,lim,title in zip(axs,[(47,51),(0,100)],['Misleading truncated bars','Zero-baseline comparison']):
    ax.bar(['A','B'],[48,50],color=[COL[0],COL[1]],width=.55);ax.set(ylim=lim,title=title,ylabel='Conversion (%)')
    for i,v in enumerate([48,50]): ax.text(i,v+.08 if lim[0]==47 else v+1.5,f'{v}%',ha='center',fontweight='bold')
fig.suptitle('Same data, different visual impression',fontweight='bold');savefig(fig,35)

# Supplementary figures and display equations for the instructional edition.
def supplement(n, fig_id, caption, note, chart=None):
    if chart: plot(fig_id,*chart)
    target=ROOT/next(f for i,f,*_ in CH if i==n)
    doc=target.read_text(encoding='utf-8')
    insert=f'\n\n![{caption}](figures/{fig_id:02}.png){{fig-alt="{caption}" width="95%"}}\n\n{note}\n\n'
    target.write_text(doc.replace('\n## What the analysis cannot tell us',insert+'## What the analysis cannot tell us',1),encoding='utf-8')
supplement(15,36,'Expected marketing ROI under different average order values.','With 200 purchases, 40% contribution and $5,000 cost, the ROI crosses zero at $62.50 AOV. Notice how the response funnel links to the financial threshold.',('Direct marketing scenario: average order value','Average order value ($)','ROI (%)',[40,50,60,70,80,90,100,110,120],[('ROI',[(200*v*.4-5000)/5000*100 for v in range(40,121,10)])],'line'))
supplement(18,37,'Items purchased per hour, by day type.','This view is more relevant for inventory and replenishment than customer footfall alone.',('Total items by hour','Hour','Items',[9,12,15,18],[('Weekday',[20,50,90,30]),('Saturday',[52,150,216,135])],'line'))
supplement(18,38,'Items per visitor by hour, by day type.','Normalising by visitors changes the comparison and highlights basket behaviour independent of traffic.',('Items purchased per visitor','Hour','Items / visitor',[9,12,15,18],[('Weekday',[20/100,50/250,90/120,30/150]),('Saturday',[52/130,150/300,216/240,135/180])],'line'))
supplement(19,39,'Average monthly rate by region.','A horizontal bar chart is particularly useful for ranking geographic categories; these are averages of three observed monthly rates, not official annual rates.')
fig,ax=plt.subplots(figsize=(8.7,4.1),layout='constrained');ax.barh(['C','A','B'],[4.6666667,5.5,7],color=COL[0]);ax.set(title='Average of monthly regional unemployment rates',xlabel='Rate (%)');savefig(fig,39)
months=[datetime(2025,i,1).strftime('%b') for i in range(1,13)]
supplement(20,40,'Viewing-event frequency by calendar month.','Month order is chronological, not alphabetical.',('Viewing by month','Month','Events',months,[('Events',[sum(datetime.fromisoformat(r[1]).month==m for r in events) for m in range(1,13)])],'bar'))
days=['Mon','Tue','Wed','Thu','Fri','Sat','Sun']
supplement(20,41,'Viewing-event frequency by weekday.','Counts are not duration; use average or total duration if that is the business question.',('Viewing by weekday','Weekday','Events',days,[('Events',[sum(datetime.fromisoformat(r[1]).weekday()==i for r in events) for i in range(7)])],'bar'))
bands=['00–04','04–08','08–12','12–16','16–20','20–24']
supplement(20,42,'Viewing-event frequency by six time bands.','Early morning bands can be zero without being missing, because all 500 events were recorded and grouped.',('Viewing by time of day','Local start time','Events',bands,[('Events',[sum(datetime.fromisoformat(r[1]).hour//4==i for r in events) for i in range(6)])],'bar'))
supplement(20,43,'Distribution of viewing session duration.','The bins are non-overlapping; an exactly 60-minute event belongs to 60–<120 minutes.',('Viewing session length','Minutes','Events',['0–<10','10–<30','30–<60','60–<120','120+'],[('Events',[sum(r[2]==v for r in events) for v in [7,20,40,80,140]])],'bar'))
wk=[sum(r[3]==d and datetime.fromisoformat(r[1]).weekday()<5 for r in events) for d in ['TV','Laptop','Mobile']]
we=[sum(r[3]==d and datetime.fromisoformat(r[1]).weekday()>=5 for r in events) for d in ['TV','Laptop','Mobile']]
supplement(20,44,'Device share of events for weekdays versus weekends.','Compare percentages with each subset’s own denominator; weekdays contain more calendar days, so raw totals are not the same as propensity per day.',('Device mix by day type','Device','Share of events (%)',['TV','Laptop','Mobile'],[('Weekday',[100*v/sum(wk) for v in wk]),('Weekend',[100*v/sum(we) for v in we])],'bar'))
supplement(11,45,'Two-way sensitivity of CLV to churn and monthly contribution.','This heatmap mirrors the Excel grid. Both assumptions are hypothetical; the colour scale does not show probability.')
fig,ax=plt.subplots(figsize=(8,5),layout='constrained'); ch=[.02,.05,.10]; c=[20,25,30]; m=np.array([[v/h-100 for v in c] for h in ch]); im=ax.imshow(m,cmap='YlGnBu',aspect='auto')
ax.set(xticks=range(3),xticklabels=['$20','$25','$30'],yticks=range(3),yticklabels=['2%','5%','10%'],xlabel='Contribution per month',ylabel='Monthly churn',title='Net CLV ($) under combined assumptions'); ax.grid(False)
for i in range(3):
    for j in range(3): ax.text(j,i,f'${m[i,j]:,.0f}',ha='center',va='center',color='white' if m[i,j]>800 else '#172333',fontweight='bold')
fig.colorbar(im,ax=ax,label='Estimated CLV ($)');savefig(fig,45)

# Display equations: plain-language explanations remain adjacent to them.
equations={
2:r'\text{Quarterly revenue}=\sum_{t=1}^{3}\text{Monthly revenue}_t',
3:r'\bar{x}=\frac{1}{n}\sum_{i=1}^{n}x_i,\qquad s=\sqrt{\frac{\sum_i(x_i-\bar{x})^2}{n-1}}',
4:r'\text{Revenue per salesperson}=\frac{\text{Regional revenue}}{\text{Sales headcount}}',
5:r'\text{Profit margin}=\frac{\text{Revenue}-\text{Relevant costs}}{\text{Revenue}}',
6:r'\text{Market share}=\frac{\text{Brand sales}}{\text{Market sales}}',
7:r'g=\frac{x_{t}-x_{t-1}}{x_{t-1}}',
8:r'\text{Relative share}=\frac{\text{Focal sales}}{\text{Largest other competitor sales}}',
10:r'\operatorname{CLV}_T=-CAC+\sum_{t=1}^{T}\frac{c(1-h)^{t-1}}{(1+d)^t}',
11:r'\operatorname{CLV}=\frac{c}{h}-CAC',
12:r'n_t=\left(p+q\frac{N_{t-1}}{m}\right)(m-N_{t-1}),\quad N_t=N_{t-1}+n_t',
14:r'\text{GRP}=\text{Reach (0--100)}\times\text{Average frequency}',
15:r'\text{ROI}=\frac{\text{Incremental contribution}-\text{Campaign cost}}{\text{Campaign cost}}',
17:r'\text{Conversion rate}=\frac{\text{Conversions}}{\text{Eligible visits}}',
18:r'\frac{\text{Revenue}}{\text{Visitors}}=\frac{\text{Transactions}}{\text{Visitors}}\times\frac{\text{Revenue}}{\text{Transactions}}',
19:r'\text{Combined rate}=\frac{\sum_i\text{Unemployed}_i}{\sum_i\text{Labour force}_i}',
21:r'\text{CAC}=\frac{\text{Acquisition expenditure}}{\text{New customers}}',
22:r'S_k=\prod_{t=1}^{k}(1-h_t)',
23:r'Q_{BE}=\frac{F}{P-v}\quad\text{when }P>v',
24:r'E=\frac{(Q_2-Q_1)/[(Q_2+Q_1)/2]}{(P_2-P_1)/[(P_2+P_1)/2]}',
25:r'\operatorname{CAGR}=\left(\frac{V_{\mathrm{end}}}{V_{\mathrm{start}}}\right)^{1/n}-1',
26:r'\text{Penetration}=\frac{\text{Unique eligible adopters}}{\text{Eligible population}}',
27:r'\text{NPS}=100\frac{n_{9-10}-n_{0-6}}{n_{0-10}}',
29:r'R_{c,k}=\frac{\text{Active at age }k\text{ of cohort }c}{\text{Original size of cohort }c}',
31:r'r=\frac{\sum_i(x_i-\bar{x})(y_i-\bar{y})}{\sqrt{\sum_i(x_i-\bar{x})^2\sum_i(y_i-\bar{y})^2}}',
32:r'\widehat\Delta=\hat p_B-\hat p_A,\qquad CI_{95\%}=\widehat\Delta\pm1.96\,SE',
33:r'\widehat y_i=b_0+b_1x_i,\qquad e_i=y_i-\widehat y_i',
34:r'\text{Practical value}\ne\text{statistical significance}'
}
for n,eq in equations.items():
    p=ROOT/next(f for i,f,*_ in CH if i==n);s=p.read_text();p.write_text(s.replace('## Work along in Excel','$$\n'+eq+'\n$$\n\n## Work along in Excel',1))
with (ROOT/'data/catalogue.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['Chapter','File','Title','Curriculum_connection','Rows']);w.writerows(CH)
(ROOT/'scripts'/'chapter_manifest.json').write_text(json.dumps(CH,indent=2,ensure_ascii=False),encoding='utf8')
