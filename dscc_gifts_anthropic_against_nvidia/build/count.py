"""Adds up the lines. Writes tables/totals.tsv and people.tsv, or compares them with --check, and looks whether the README gives the same sums."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
H=Path(__file__).resolve().parent.parent;T=H/'tables';L=lambda n:list(csv.DictReader(open(T/(n+'.tsv'),encoding='utf-8'),delimiter='\t'));e=[]
X={'DSCC':L('lines'),'NRSC':L('lines_nrsc')};F={(r['committee'],r['filing']) for r in L('reports')}
key=lambda r:(r['name'].split(', ')[0].upper(),r['name'].split(', ')[1].upper().split(' ')[0])
tot=[];ppl=[];V={}
for c in X:
    s=[(r['filing'],r['line_of_the_file']) for r in X[c]]
    if len(set(s))!=len(s):e.append(c+': a line stands twice')
    for r in X[c]:
        if (c,r['filing']) not in F:e.append(c+': a line from no report of the list')
        if not '2025-01-01'<=r['date']<='2026-11-23':e.append(c+': date '+r['date'])
        if (r['cut']=='direct')!=(r['joint_fund']==''):e.append(c+': joint fund')
    for k in('Anthropic','Nvidia'):
        for cut in('direct','share of a joint fund','together'):
            q=[r for r in X[c] if r['company']==k and cut in(r['cut'],'together')];v=sum((D(r['amount']) for r in q),D(0));V[c,k,cut]=v;tot.append((c,k,cut,f'{v:.2f}',len({key(r) for r in q}),len(q)))
        P={}
        for r in X[c]:
            if r['company']==k:p=P.setdefault(key(r),[r['name'],D(0),D(0)]);p[1 if r['cut']=='direct' else 2]+=D(r['amount'])
        ppl+=[(c,k,n,f'{a:.2f}',f'{b:.2f}',f'{a+b:.2f}') for n,a,b in sorted(P.values(),key=lambda p:(-p[1],-p[2],p[0]))]
t=(H/'README.md').read_text(encoding='utf-8') if (H/'README.md').exists() else ''
m=lambda v:'$'+(f'{v:,.0f}' if v==int(v) else f'{v:,.2f}')
for k,v in V.items():
    if t and v and m(v) not in t:e.append(f'README lacks {m(v)} {k}')
for n,h,R in(('totals','committee company cut usd people lines',tot),('people','committee company name direct shares_of_joint_funds together',ppl)):
    s=h.replace(' ','\t')+'\n'+''.join('\t'.join(map(str,r))+'\n' for r in R);f=T/(n+'.tsv')
    if '--check' in sys.argv:
        if f.read_text(encoding='utf-8')!=s:e.append(n+'.tsv differs')
    else:f.write_text(s,encoding='utf-8');print(s if n=='totals' else '',end='')
print('count: PASS' if not e else 'count: FAIL '+'; '.join(e));sys.exit(bool(e))
