"""Adds up the checks again out of the reports as they were filed, for both parties.
python3 -I data/recount.py FOLDER   (the folder has the files named in sources.tsv)"""
import csv,re,sys
from collections import defaultdict
from pathlib import Path
O=Path(__file__).resolve().parent.parent; rd=lambda n:list(csv.DictReader(open(O/n,encoding='utf-8'),delimiter='\t')); P=Path(sys.argv[1]); bad=[]; cents=lambda s:int(round(float(s)*100)); usd=lambda c:f'${c/100:,.2f}'
B=rd('tables/both_sides.tsv'); want={(r['super_pac'],re.sub('[^A-Z]','',r['nonprofit'].upper())):r for r in B}; got=defaultdict(lambda:[0,0,0]); n=0; days=defaultdict(list)
for r in rd('tables/the_reports.tsv'):
    for l in open(P/(r['report']+'.fec'),encoding='latin-1'):
        c=[x.strip().strip('"').strip() for x in l.rstrip().split(chr(28))]
        if not c[0].startswith('SA') or len(c)<21: continue
        k=re.sub('[^A-Z]','',re.sub(r',? INC[.]?$','',c[6].upper()))
        if (r['super_pac'],k) in want:
            n+=1; a=cents(c[20]); g=got[(r['super_pac'],k)]; g[0]+=a; g[1]+=a*(c[19]>='20260304'); g[2]+=a*('20261015'<=c[19]<='20261103'); days[k].append((c[19],a,r['report']))
T={}
for (s,k),r in want.items():
    if k=='TOGETHER': continue
    g=got[(s,k)]; print(s,'|',r['nonprofit'],*map(usd,g)); t=T.setdefault(s,[0,0,0]); T[s]=[x+y for x,y in zip(t,g)]
    if [usd(x) for x in g]!=[r['since_january_2025'],r['since_march_4_2026'],r['october_15_to_election_day']]: bad.append(r['nonprofit'])
for s,t in T.items():
    print(s,'| together',*map(usd,t)); r=want[(s,'TOGETHER')]
    if [usd(x) for x in t]!=[r['since_january_2025'],r['since_march_4_2026'],r['october_15_to_election_day']]: bad.append(s)
if n!=len(rd('tables/all_gifts.tsv')) or sum(cents(r['dollars']) for r in rd('tables/all_gifts.tsv'))!=sum(t[0] for t in T.values()): bad.append('all_gifts.tsv')
for f,k in (('the_checks.tsv','MAJORITYFORWARD'),('the_other_side.tsv','ONENATION')):
    if [(r['dollars'],r['report']) for r in rd('tables/'+f)]!=[(usd(a),q) for _,a,q in sorted(days[k])]: bad.append(f)
sp=next(P/r['file'] for r in rd('sources.tsv') if r['source_id']=='S2').read_text(encoding='utf-8',errors='replace'); sp=re.sub(r'\s+',' ',sp); sp=sp[sp.find('Mr. SCHUMER.'):sp.find('I yield the floor')]
for r in rd('tables/the_words.tsv'):
    w=r['word']; x=len(re.findall(r'\bAI\b',sp)) if w=='AI' else sp.lower().count(w.lower())
    if str(x)!=r['times_in_the_speech'] or len(sp)<11000: bad.append('the word '+w)
print(n,'gifts'); print('recount: PASS' if not bad else 'recount: FAIL '+'; '.join(bad))
