"""Build a portable academic-book preview without requiring Quarto.
Quarto remains the canonical publishing engine. Requires Pandoc and PyYAML.
"""
from pathlib import Path
import re, subprocess, html, tempfile, base64, yaml
R=Path(__file__).resolve().parents[1]
q=yaml.safe_load((R/'_quarto.yml').read_text())
groups=[]; chapters=[]
def chunk(label, files):
    entries=[]
    for f in files:
        if not isinstance(f,str): continue
        p=R/f; title=re.search(r'^# (.*)$',p.read_text(),re.M).group(1)
        title=re.sub(r'\s*\{[^}]*\}$','',title)
        if re.match(r'^\d\d-',f): title=str(int(f[:2]))+'. '+title
        ident='ch-'+p.stem
        entries.append((f,title,ident));chapters.append((f,title,ident))
    if entries: groups.append((label,entries))
intro=[i for i in q['book']['chapters'] if isinstance(i,str) and i!='references.qmd']
chunk('Getting started',intro)
for i in q['book']['chapters']:
    if isinstance(i,dict): chunk(i['part'],i['chapters'])
chunk('Reference materials',q['book']['appendices']+['references.qmd'])
mapping={f:ident for f,_,ident in chapters}
nav=[]
for label, entries in groups:
    nav.append('<div class="nav-group"><div class="group-title">'+html.escape(label)+'</div><ul>')
    for f,title,ident in entries:
        nav.append('<li><a href="#'+ident+'" data-chapter="'+ident+'">'+html.escape(title)+'</a></li>')
    nav.append('</ul></div>')
parts=[]
for f,title,ident in chapters:
    s=(R/f).read_text()
    s=re.sub(r'^# .*$',lambda m:'# '+title+' {#'+ident+'}',s,count=1,flags=re.M)
    def sub(m):
        level,txt=m.groups(); slug=re.sub(r'[^a-z0-9]+','-',txt.lower()).strip('-')
        return level+' '+txt+' {#'+ident+'-'+slug+'}'
    s=re.sub(r'^(#{2,4}) (.+)$',sub,s,flags=re.M)
    s=re.sub(r'\]\(([^()]+\.qmd)\)',lambda m:'](#'+mapping.get(m[1],m[1])+')',s)
    parts.append(s)
css=(R/'styles.css').read_text()+"""
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:1.5rem}
body{margin:0;color:#26333e;background:#fff;font:17px/1.7 Georgia,Cambria,serif}
a{color:#24587a;text-decoration:none}a:hover{text-decoration:underline}
#chapters{position:fixed;inset:0 auto 0 0;width:280px;overflow:auto;padding:1.4rem 1.2rem;background:#f5f6f8;border-right:1px solid #d6dde4;font:14px/1.45 system-ui,sans-serif;z-index:3}
.brand{display:block;font:bold 1.3rem/1.25 Georgia,serif;color:#203b50;margin-bottom:.35rem}
.author{color:#617182;font:italic .87rem/1.3 Georgia,serif}
#filter{width:100%;font:inherit;border:1px solid #c3cdd6;border-radius:4px;background:white;padding:.6rem;margin:1rem 0 .7rem}
.group-title{font-weight:700;color:#435565;font-size:.76rem;letter-spacing:.035em;margin:1.1rem 0 .25rem}
#chapters ul{padding:0;margin:0;list-style:none}#chapters li{margin:0}
#chapters li a{display:block;padding:.36rem .45rem;color:#3b4d5d;border-left:3px solid transparent}
#chapters li a.active{border-left-color:#24587a;background:#e3ebf0;color:#183d56;font-weight:650}
main{margin-left:280px;margin-right:220px;padding:2.5rem 3rem 4rem;max-width:1200px;min-width:0}
main h1{font-size:2.25rem;line-height:1.2;margin:0 0 1.35rem}main h2{font-size:1.55rem;line-height:1.3}main h3{font-size:1.2rem}
main section.level1{max-width:850px;margin:0 auto 3rem}main p{margin:.8rem 0}main ol,main ul{padding-left:1.55rem}
main li{margin:.45rem 0}main ol li p{margin:.55rem 0}
table{width:100%;border-collapse:collapse;margin:1.3rem 0;display:block;overflow-x:auto}
td,th{border-bottom:1px solid #dbe2e7;padding:.48rem .65rem;text-align:left;vertical-align:top}th{color:#203a4b;background:#f1f4f6}
figure img{display:block;max-width:100%;height:auto;margin:auto}figure{margin:1.5rem 0}
pre{padding:1rem;overflow:auto;background:#eef2f4}math[display="block"]{max-width:100%;overflow-x:auto}
#on-page{position:fixed;top:0;right:0;width:220px;height:100vh;padding:2rem 1.1rem;overflow-y:auto;border-left:1px solid #edf0f3;font:13px/1.45 system-ui,sans-serif}
#on-page strong{display:block;margin-bottom:.5rem}#on-page a{display:block;padding:.31rem .1rem;color:#476177}
#chapter-nav{display:flex;justify-content:space-between;gap:1rem;max-width:850px;margin:auto;border-top:1px solid #d6dde4;padding-top:1rem;font:14px/1.4 system-ui,sans-serif}
#chapter-nav a:empty{visibility:hidden}#mobile-menu{display:none}
@media(max-width:1160px){#on-page{display:none}main{margin-right:0;padding:2rem 2.2rem}}
@media(max-width:720px){#chapters{position:static;width:auto;height:auto;max-height:45vh;padding:1rem}main{margin:0;padding:1.4rem 1rem}main h1{font-size:1.8rem}#mobile-menu{display:block;position:sticky;top:0;z-index:2;background:#eef2f5;padding:.5rem 1rem;font:14px system-ui}#chapters.closed{display:none}}
"""
js="""
(function(){
const pages=[...document.querySelectorAll('main > section.level1')];
const links=[...document.querySelectorAll('#chapters a[data-chapter]')];
const toc=document.getElementById('section-links');
const prev=document.getElementById('prev'),next=document.getElementById('next');
function show(){
 let id=decodeURIComponent(location.hash.slice(1))||pages[0].id;
 let target=document.getElementById(id);
 let page=target&&target.closest('main > section.level1');
 if(!page){page=pages[0];target=page;}
 if(!page)return;
 pages.forEach(p=>p.hidden=p!==page);
 links.forEach(a=>a.classList.toggle('active',a.dataset.chapter===page.id));
 toc.replaceChildren();
 page.querySelectorAll('section.level2, section.level3').forEach(s=>{
   const h=s.firstElementChild;if(!h)return;
   const a=document.createElement('a');a.href='#'+s.id;a.textContent=h.textContent;
   if(s.classList.contains('level3'))a.style.paddingLeft='1rem';toc.appendChild(a);
 });
 const i=pages.indexOf(page);
 for(const [el,j,arrow] of [[prev,i-1,'← '],[next,i+1,'→ ']]){
   if(pages[j]){el.href='#'+pages[j].id;el.textContent=arrow+pages[j].firstElementChild.textContent;}
   else{el.removeAttribute('href');el.textContent='';}
 }
 requestAnimationFrame(()=>{if(target===page)window.scrollTo(0,0);else target.scrollIntoView();});
}
window.addEventListener('hashchange',show);show();
const filter=document.getElementById('filter');
filter.addEventListener('input',()=>{const q=filter.value.toLowerCase();links.forEach(a=>a.parentElement.hidden=!a.textContent.toLowerCase().includes(q));});
document.getElementById('mobile-menu').addEventListener('click',()=>document.getElementById('chapters').classList.toggle('closed'));
})();
"""
title=q['book']['title']; author=q['book']['author']
template='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+html.escape(title)+'''</title><style>'''+css+'''</style></head><body>
<button id="mobile-menu" type="button">Contents</button>
<nav id="chapters" aria-label="Book chapters"><a class="brand" href="#ch-index">'''+html.escape(title)+'''</a><div class="author">'''+html.escape(author)+'''</div><input id="filter" type="search" placeholder="Find a chapter" aria-label="Find a chapter">'''+''.join(nav)+'''</nav>
<aside id="on-page" aria-label="On this page"><strong>On this page</strong><div id="section-links"></div></aside>
<main>$body$<nav id="chapter-nav" aria-label="Chapter navigation"><a id="prev"></a><a id="next"></a></nav></main><script>'''+js+'''</script></body></html>'''
# Pandoc's template parser treats dollar signs specially; only the body placeholder is intentional.
with tempfile.TemporaryDirectory() as folder:
    t=Path(folder)/'preview.html';t.write_text(template)
    inp=Path(folder)/'book.md';inp.write_text('\n\n'.join(parts))
    out=R/'preview.html'
    subprocess.run(['pandoc',str(inp),'--standalone','--metadata=title:'+title,'--embed-resources','--section-divs','--mathml','--from=markdown+raw_html','--to=html5','--template='+str(t),'--resource-path='+str(R),'--output='+str(out)],cwd=R,check=True)
    s=out.read_text()
    # Embed data files as downloadable data URLs so the standalone preview does not depend on the ZIP.
    def embed(m):
        name=m.group(1); path=R/'data'/name
        if not path.is_file(): return m.group(0)
        b64=base64.b64encode(path.read_bytes()).decode()
        return 'href="data:text/csv;charset=utf-8;base64,'+b64+'" download="'+html.escape(name)+'"'
    s=re.sub(r'href="data/([^"]+\.csv)"',embed,s)
    out.write_text(s)
print('Rendered',len(chapters),'book sections and embedded datasets into',out)
