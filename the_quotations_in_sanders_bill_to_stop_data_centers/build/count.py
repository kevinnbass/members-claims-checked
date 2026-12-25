"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder: python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,json,re,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
V,Y,Q=(rows('tables/'+n+'.tsv') for n in('the_seventeen','the_days','quotations')); S=rows('sources.tsv'); AD={z['source_id']:z['address'] for z in S}
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-','\xa0':' '})
def plain(t): return re.sub(r'\s+',' ',re.sub(r'\bthat\'s\b','that is',re.sub(r'(\d) ?- ?(\d)',r'\1 to \2',t.translate(fix).lower())))
words=lambda t:re.findall(r"[a-z0-9']+",plain(t)); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower()
def compare(b,o):
    'word for word: all words of the bill stand in the original in a row; cut: the bill has a period where the original goes on after a comma'
    for part in b.split('. . .'):
        m=re.search(r"(?<![a-z0-9'])"+r"[^a-z0-9']+".join(map(re.escape,words(part)))+r"(?![a-z0-9'])(.?)",plain(o))
        if not m: return 'changed words'
        if part.endswith('.') and m[1]==',': return 'cut at a comma'
    return 'word for word'
NUM='zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty'.split()
def render():
    N={k:sum(v['how_they_compare']==k for v in V) for k in('word for word','cut at a comma','changed words')}; N['ALL']=len(V); N['PASSAGES']=len(V)+2
    q={z['id']:z['words'] for z in Q}; short=lambda t:t if len(t)<150 else t[:t.rfind(' ',0,110)]+' [...]'
    tab='\n'.join(f"| {v['section']} | {v['who']} | \"{short(v['words_in_the_bill'])}\" | {v['how_they_compare']} | "+f"[{v['said_in']}]({AD[v['source_id']]}) |" for v in V)
    day='\n'.join(f"| {d['day']} | "+(f"{d['what']} ([X]({AD[d['source_id']]}))" if '"' in d['what'] else f"[{d['what']}]({AD[d['source_id']]})")+' |' for d in Y)
    def mark(m):
        k=m[1]
        if k=='TABLE': return tab
        if k=='DAYS': return day
        if k=='SITE': return f'{(2250+1400)/640:.1f}'
        if k=='MANHATTAN': return f'{58683879/2589988.110336:.1f}'
        if k in AD: return AD[k]
        if k in q: return q[k]
        if k.endswith('-1') and k[:-2] in q: return q[k[:-2]][:-1]
        if k in N: return str(N[k])
        if k.endswith(':word'): return NUM[N[k[:-5]]]
        return V[int(k[1:])-1]['words_in_the_bill' if k[0]=='B' else 'words_in_the_original']
    return re.sub(r'<<([^<>]+)>>',mark,(O/'build/page.txt').read_text(encoding='utf-8')).split('=====LIMITS=====\n')
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(29)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(27)] or [v['n'] for v in V]!=[str(i+1) for i in range(17)] or len(Y)!=7: bad('ids of the lines')
    for v in V:
        k=compare(v['words_in_the_bill'],v['words_in_the_original'])
        if k!=v['how_they_compare']: bad(f"line {v['n']}: the two sides compare as: {k}")
    for z in S:
        if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
    T,LI=render()
    if '--write' in sys.argv: (O/'README.md').write_text(T,encoding='utf-8'); (O/'LIMITS.md').write_text(LI,encoding='utf-8')
    pic=lambda t:re.sub(r'(?s)\n## Draw the card again\n.*\Z','',re.sub(r'(?m)\A(.*\n\n)(?:PICTURE_LINE_HERE|!\[[^\]]*\]\(CARD\.png\))\n',r'\1\n',t))
    a,b=pic((O/'README.md').read_text(encoding='utf-8')).split('\n'),pic(T).split('\n')
    if a!=b: bad('the page is not what the tables give, line '+str(next((i+1 for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b))+1)))
    if (O/'LIMITS.md').read_text(encoding='utf-8')!=LI: bad('LIMITS.md is not what the text gives')
    for z in S:
        if '('+z['address']+')' not in T: bad('source without a link: '+z['source_id'])
    for z in Q:
        if z['words'].rstrip(',') not in T: bad(z['id']+' does not stand on the page')
except (KeyError,ValueError,IndexError,TypeError,OSError) as x: bad('a cell: '+repr(x)[:90])
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
        def text(p):
            t=p.read_text(encoding='utf-8',errors='replace')
            if p.suffix=='.json': j=json.loads(t); return j.get('tweet',j)['text']
            t=re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t); return re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>','' if p.suffix=='.htm' else ' ',t)))
        X={i:text(p) for i,p in G.items()}; loose=lambda t:re.sub(r'[^a-z0-9%]+','',t.translate(fix).lower()); N={i:loose(t) for i,t in X.items()}; k=0
        b=X['S1']; b=b[b.index('SEC. 2. FINDINGS.'):b.index('SEC. 3. MORATORIUM')].replace('entry- level','entry-level'); got=re.findall(r"``(.*?)''",b)
        if len(got)!=19 or got.count('godfather')!=1 or got.count('Pause Giant AI Experiments')!=1: bad('the passages in quotation marks in section 2')
        got=[g for g in got if g not in('godfather','Pause Giant AI Experiments')]
        for v,g in zip(V,got):
            if v['words_in_the_bill']!=g: bad(f"line {v['n']}: the bill has other words: {g[:60]}")
        if len(got)!=len(V): bad('the number of quotations in the bill')
        part=None; sec=[]
        for m in re.finditer(r"\((1|2)\) leading experts|\(([A-J])\) (?=[A-Z]|artificial intelligence pioneers|more than)|\((i{1,2})\) in 20|``(.*?)''",b):
            if m[1]: part=m[1]; let=''; ro=''
            elif m[2]: let=m[2]; ro=''
            elif m[3]: ro=m[3]
            elif m[4] not in('godfather','Pause Giant AI Experiments'): sec.append(f'2({part})({let})'+(f'({ro})' if ro else ''))
        if sec!=[v['section'] for v in V]: bad('the sections of the quotations')
        WHO={'Elon Musk':'Elon Musk','Dario Amodei':'Dario Amodei','Bill Gates':'Bill Gates','Mustafa Suleyman':'Mustafa Suleyman','Jim Farley':'Jim Farley','Larry Ellison':'Larry Ellison','Geoffrey Hinton':'Geoffrey Hinton','Sam Altman':'Sam Altman','the open letter of 2023':'cosigned an open letter','the statement of 2025':'technology leaders, who have called for'}
        for v in V:
            i=b.find(v['words_in_the_bill'][:40]); c=[(b.rfind(x,0,i),w) for w,x in WHO.items()]
            if max(c)[1]!=v['who']: bad(f"line {v['n']}: the bill has {max(c)[1]}")
            for o in filter(None,v['words_in_the_original'].split(' || ')):
                if loose(o) in N[v['source_id']]: k+=1
                else: bad(f"line {v['n']}: the original is not in the copy of {v['source_id']}")
        for z in Q:
            if loose(z['words']) in N[z['source_id']]: k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        if not re.search(r'New York County 58683879 ',X['S28']): bad('the land of Manhattan')
        for w,s in (('IN THE SENATE OF THE UNITED STATES March 25, 2026 Mr. Sanders introduced the following bill','S1'),("roughly 1,400 acres",'S26'),('2,250-acre','S26'),('is building a data center in the State of Louisiana that is the size of Manhattan','S1'),('the AI revolution will be 10 times bigger than the industrial revolution and 10 times faster','S1'),('plans to replace at least 600,000 warehouse workers with robots','S1'),('would support an AI pause if he knew other countries and companies also paused development','S1'),("slow down AI development if other countries also slowed down",'S1'),('this bill will stop a global race','S6'),('we need a five year','S29'),('mutually agreed upon. Slowdown','S29'),('Boy, the commercial value is in the tens of trillions.','S29'),('for years to think big','S1'),('most white-collar work ``will be fully','S1'),('March 2, 2026','S7'),('5% annual wealth tax','S7'),('Rep. Ro Khanna','S7'),('by denying them the resources they need to build it','S2'),('namely chips and semiconductor manufacturing equipment','S2'),('Last night, 43 of 44 communities voted for one locally.','S8'),('September 2026','S3'),('Level 4. A full pacing','S3'),('expressly terminates the moratorium','S1'),('review and approve artificial intelligence products before those products are released','S1'),('the construction or upgrading of new or existing artificial intelligence data centers may not commence or proceed until','S1'),('otherwise in the training or deployment of artificial intelligence models at scale','S1'),('In February, Dario Amodei, the head of Anthropic, said he was “absolutely in favor of trying” to slow down AI development if other countries also slowed down.','S6'),('advocate for a pause if every other company and country would do the same','S23'),('by 2033','S24')):
            if loose(w) not in N[s]: bad(f'{s} does not say: {w[:60]}')
        print(k,'passages found in the copies')
for f in F: print('BAD',f)
print(len(V),'quotations of the bill,',len(Q),'others,',len(S),'sources'); print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
