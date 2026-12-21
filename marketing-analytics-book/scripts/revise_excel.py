"""Expand the original scaffolded chapter steps with argument and interface explanations."""
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[1]
source=(ROOT/'scripts/excel_annotations.txt').read_text()
parts=re.split(r'^([0-9]{2})\s*$',source,flags=re.M)
notes={int(parts[i]):parts[i+1].strip().splitlines() for i in range(1,len(parts),2)}
assert set(notes)==set(range(1,36))
for p in sorted(ROOT.glob('[0-9][0-9]-*.qmd')):
    n=int(p.name[:2]); doc=p.read_text()
    doc=doc.replace('## Why this matters','## Conceptual foundations').replace('## Concept and calculation','## Measurement and calculation').replace('## Work along in Excel','## Excel application').replace('### Guided steps','### Procedure in Excel').replace('## Visualise and interpret','## Results and interpretation').replace('## What the analysis cannot tell us','## Assumptions and limitations').replace('## Try it yourself','## Exercises').replace('**Learning question:**','**Analytical question:**').replace('**Curriculum connection:**','**Curriculum source:**')
    pattern=r'(### Procedure in Excel\n\n)(.*?)(\n\n### Check your work)'
    m=re.search(pattern,doc,re.S)
    if not m: raise ValueError(p)
    rows=m.group(2).splitlines()
    explanations=notes[n]
    assert len(rows)==len(explanations),(n,len(rows),len(explanations))
    blocks=[]
    for step,exp in zip(rows,explanations):
        blocks.append(step+'\n\n   '+exp.replace('@@',chr(96)))
    doc=doc[:m.start()]+m.group(1)+'\n\n'.join(blocks)+m.group(3)+doc[m.end():]
    p.write_text(doc)
print('Expanded all 35 Excel procedures.')
