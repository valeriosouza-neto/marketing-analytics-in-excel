from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch
P=Path(__file__).resolve().parents[1]/'figures/excel'
P.mkdir(exist_ok=True)
def save(fig,name):
    for ext in ['png','svg']: fig.savefig(P/f'{name}.{ext}',dpi=170,bbox_inches='tight',facecolor='white')
    plt.close(fig)
fig,ax=plt.subplots(figsize=(10,4.5));ax.set_xlim(0,10);ax.set_ylim(0,4.5);ax.axis('off')
ax.text(.15,4.25,'Constructing a formula from cell references',fontsize=16,weight='bold',color='#243849')
ax.add_patch(Rectangle((.25,3.45),1.2,.48,facecolor='#edf2f5',edgecolor='#738699'));ax.text(.85,3.69,'F2',ha='center',va='center',fontsize=12)
ax.text(1.75,3.69,'fx',fontsize=13,style='italic',ha='center',va='center')
ax.add_patch(Rectangle((2.05,3.45),7.65,.48,facecolor='white',edgecolor='#738699'));ax.text(2.25,3.69,'=B2/C2',fontfamily='monospace',fontsize=13,va='center',color='#24587a')
labels=['','A','B','C','D','E','F']; widths=[.48,1.15,1.58,1.75,1.56,1.55,1.38]
rows=[labels,['1','Product','Own units','Rival units','Prior market','Current market','Relative share'],['2','A','1800','1000','10000','11500','1.8'],['3','B','1500','1000','10000','10300',''],['4','C','400','1000','10000','12000','']]
for i,row in enumerate(rows):
    x=.25;y=3.15-(i+1)*.45
    for j,label in enumerate(row):
        color='#edf2f5' if i==0 or j==0 else ('#e2edf6' if i==2 and j in (2,3) else 'white')
        ax.add_patch(Rectangle((x,y),widths[j],.45,facecolor=color,edgecolor='#b8c3ce',linewidth=.8))
        ax.text(x+widths[j]/2,y+.225,label,fontsize=8.6 if i==1 else 10,ha='center',va='center')
        if i==2 and j==6:
            ax.add_patch(Rectangle((x,y),widths[j],.45,fill=False,edgecolor='#386b87',linewidth=2.3))
            ax.add_patch(Rectangle((x+widths[j]-.04,y-.04),.08,.08,facecolor='#386b87'))
            end=(x+widths[j],y)
        x+=widths[j]
ax.annotate('Fill handle: drag down to copy the formula',xy=end,xytext=(7.8,.60),ha='center',fontsize=9.6,color='#24587a',arrowprops=dict(arrowstyle='->',color='#24587a',lw=1.5))
ax.text(.25,.22,'B2 and C2 are inputs; F2 is the result.',fontsize=10.2,color='#34495e');save(fig,'cell-references')
fig,ax=plt.subplots(figsize=(10,4.7));ax.set_xlim(0,10);ax.set_ylim(0,4.7);ax.axis('off')
def node(x,y,w,h,label,fc='#f1f5f8'):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,boxstyle='round,pad=.05',edgecolor='#58768d',facecolor=fc,linewidth=1.3));ax.text(x,y,label,ha='center',va='center',fontsize=11.5,weight='semibold')
def edge(a,b,label):
    ax.annotate('',xy=b,xytext=a,arrowprops=dict(arrowstyle='->',color='#526b7b',lw=1.4));ax.text((a[0]+b[0])/2,(a[1]+b[1])/2+.12,label,fontsize=10,color='#34495e',ha='center',bbox=dict(fc='white',ec='none',pad=.15))
node(5,4.05,3.4,.62,'Relative share ≥ 1?')
for x,lab in [(2.5,'Yes'),(7.5,'No')]:
    node(x,2.55,2.9,.62,'Growth ≥ 10%?');edge((5,3.72),(x,2.9),lab)
for x,src,label,res in [(1.25,2.5,'Yes','Star'),(3.75,2.5,'No','Cash cow'),(6.25,7.5,'Yes','Question mark'),(8.75,7.5,'No','Dog')]:
    node(x,.88,2.3,.65,res,'#dceaf0');edge((src,2.21),(x,1.25),label)
ax.text(5,.18,'Each product follows one path; the analyst defines both cutoffs.',ha='center',fontsize=10,color='#465b6c')
save(fig,'bcg-logic')
