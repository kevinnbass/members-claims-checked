"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
RE,WO,Q=(rows('tables/'+n+'.tsv') for n in('the_reasons','the_words','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-','\ufb01':'fi','\ufb02':'fl','\ufb00':'ff'}); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower()
P={'2023':('S3',25),'2025':('S1',28),'2026, January to November':('S2',29)}; D={}; W={}
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(17)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(18)] or any(z['source_id'] not in AD for z in Q): bad('ids of the sources or quotations')
    if {r['period'] for r in RE}!=set(P): bad('the periods')
    for y,(s,k) in P.items():
        R=[r for r in RE if r['period']==y]; D[y]=d={r['reason']:int(r['job_cuts']) for r in R}
        if len(R)!=k+1 or len(d)!=k+1 or any(r['source_id']!=s for r in R) or R[-1]['reason']!='TOTAL': bad('the lines of '+y)
        if sum(v for a,v in d.items() if a!='TOTAL')!=d['TOTAL']: bad('the sum of '+y)
    a,b,c=(D[y] for y in P); n=lambda d,r:f'{d[r]:,}'; no='not in the table'; I,OU='Relocation (International)','Outsourcing Operations Outside the US'
    for r,x in {'Artificial Intelligence':(n(a,'Artificial Intelligence'),n(b,'Artificial Intelligence'),n(c,'Artificial Intelligence')),I:(no,f'**{n(b,I)}**',n(c,I)),OU:(n(a,OU),no,no),'Outsourcing, no country given':(no,no,n(c,'Outsourcing')),'All announced job cuts':(n(a,'TOTAL'),n(b,'TOTAL'),n(c,'TOTAL'))}.items(): need(f'| {r} | '+' | '.join(x)+' |')
    if I in a or OU in b or OU in c or 'Outsourcing' in a or 'Outsourcing' in b: bad('a reason that the page calls missing')
    L=sorted((v for k,v in b.items() if k!='TOTAL'),reverse=True)
    if (b['TOTAL'],b['Artificial Intelligence'],b[I],L.index(b['Artificial Intelligence'])+1,L[-1],len(L))!=(1206374,54836,20,6,20,28) or b['Artificial Intelligence']/b['TOTAL']>=.05: bad('the place of the two reasons')
    need('# Employers in America announced 1,206,374 job cuts in 2025. They blamed 54,836 of them on AI and twenty on moving overseas\n'); need(f"{n(b,'DOGE Actions')} of the cuts of 2025 stand under \"DOGE Actions\"."); need(f"also has {n(b,'Technological Update (possibly AI)')} job cuts under \"Technological Update (possibly AI)\"."); need("They aren't in the 54,836.")
    W={w['word_part']:int(w['times_in_the_bill']) for w in WO}
    if W!={'overseas':0,'offshor':0,'outsourc':0,'abroad':0,'foreign':0,'Amodei':2,'Musk':3} or any(w['source_id']!='S9' for w in WO): bad('the words in the bill')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count(z['words'])!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
NA=['Elon Musk','Dario Amodei','Demis Hassabis','Jeff Bezos','Bill Gates','Mustafa Suleyman','Jim Farley','Larry Ellison','Geoffrey Hinton','Mark Zuckerberg']
for w in ("The firm Challenger, Gray & Christmas counts the job cuts that employers in America announce, and sorts them by the reason that they give. Every job cut stands under one reason.",'| The reason given | 2023 | 2025 | 2026, January to November |\n|---|---|---|---|\n','([2023](','), [2025](',') and [2026](','), Table 4 of each report. [All lines of the three tables](','**Where the two stand in 2025:** the table has 28 reasons. AI is the sixth, with less than 5 percent of all job cuts. Moving overseas is the last one.','**AI has a second line.** In 2025 the report also has','**Since 2023:** "Since 2023, when','**Nashville:** three days before Thanksgiving people at a Kroger office there learned that they would lose their jobs. They told the local station FOX 17 about it.','Just before Christmas 2026 President Trump signed a [memorandum](','The White House has it on its site under December 24.','say that he signed it on December 23.',"That's the federal workforce and its contractors.","The magazine gives AI as the step after that:","The Reserve Bank of India puts the country's exports of software services at $221.4 billion for the last fiscal year, and 54.1 percent of that went to the United States (",'Two of the biggest of these companies are partners of Anthropic: [Infosys](',') since February 17, 2026, and [Tata Consultancy Services](',') since June 12, 2026.',"Anthropic isn't alone: OpenAI [works with Tata Consultancy Services](",'So we write employers, and not companies.',"**2024 is missing here.** We didn't get the report for that year.",'It orders an assessment within 45 days,',"It's the one company that the memorandum names:","about 3,000 corporate roles would go over three years.","told investors about an office in Bengaluru.","That's eight days after the headline.",'"Next, Kroger would standardise routine tasks across departments and use artificial intelligence to change how the work was done."',"it hasn't said how many of the 3,000 jobs go to India.",'Bangalore and Bengaluru are the same city.','That was in January 2026.','His "likely not" isn\'t in it.','There are ten names on it: '+', '.join(NA[:-1])+' and '+NA[-1]+'.','stand there 0 times, in no form of the word','says that his views are his own.',"Selling them software isn't moving a job, and we found nothing that says that Anthropic moved American jobs to India.","Claude, which is made by Anthropic, read the papers and wrote this page. Anthropic's CEO, its economist, its office in India and its job ad stand on it."): need(w)
for w in ('**How many American jobs went overseas.** Nobody has counted that.','**That employers gave a false reason.**','**That the 2 million people overseas do work that Americans did before.**',"it gives no source for it.",'**That AI takes no jobs.** The 142,393 are what employers say.','**That the one replaced the other.** The 54,836 are job cuts of one year, the 2 million are people at work today.',"**How many of Kroger's 3,000 jobs go to India.** Kroger hasn't said.",'**All of 2026.**','**2024.**'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)',']',Y); DA='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
if set(re.findall(DA+r' \d\d?(?:, 20\d\d)?\b',bare))!={'December 24','December 23','December 24, 2026','October 12, 2026','October 20, 2026','October 7, 2025','July 22, 2026','February 16, 2026','February 17, 2026','June 12, 2026'} or set(re.findall(DA+r' 20\d\d\b',bare))!={'November 2026','January 2026','March 2026'}: bad('a day on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
        def text(p):
            if p.suffix=='.pdf': return subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout
            t=p.read_text(encoding='utf-8',errors='replace')
            if p.suffix=='.json':
                j=json.loads(t); t='\n'.join(x['text'] for x in j['tweet']['article']['content']['blocks'])+'\n'+j['tweet']['author']['description'] if 'tweet' in j else j['title']+'\n'+j['location']['name']+'\n'+html.unescape(j['content'])
            return html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',t)))
        X={i:text(p) for i,p in G.items()}; N={i:norm(re.sub(r'(?m)^\s*\d{1,2}\s(?=\s)','',t) if i=='S9' else t) for i,t in X.items()}; k=0
        for z in Q:
            if norm(z['words']) in N[z['source_id']]: k+=1
            else: bad(z['id']+' is not in the copy of '+z['source_id'])
        for y,(s,_) in P.items():
            t=X[s]; t=re.sub(r'\s+',' ',t[t.index('JOB CUTS BY REASON'):])
            for r,v in D.get(y,{}).items():
                r=r.replace(' Plans','')
                if not re.search(re.escape(r)+r'(?: [\d,]+)? '+re.escape(f'{v:,}')+r'(?= |$)',t,re.I): bad(f'{y}: {r} {v:,} is not in the table of the report')
        for w,v in W.items():
            if len(re.findall(w,X['S9'],re.I))!=v: bad('the bill has another count of '+w)
        i=[X['S9'].find(x.split()[-1]) for x in NA]
        if -1 in i or i!=sorted(i): bad('the ten names of the bill')
        for w,s in (('Chief Economist at Anthropic. Views are my own','S10'),('Applied AI Architect, Cybersecurity\nBangalore, India','S11'),('Within 45 days of the date of this memorandum','S4'),('over the next three years','S5'),('At an investor presentation on October 20','S6'),('told local television station FOX 17','S6'),('Three days before Thanksgiving, employees at a Kroger office in Nashville','S6'),('put the country\u2019s software services exports at $221.4 billion in FY26','S6'),('The US accounted for 54.1 per cent.','S6'),('In a presidential memorandum signed on December 23, titled','S17'),('announcing a partnership with Tata Consultancy Services (TCS)','S15'),('Jun 12, 2026','S15'),('Feb 17, 2026','S14'),('Tata Group, Tata Consultancy Services (TCS), and OpenAI have announced a partnership','S16'),('direct reductions to the federal workforce and its contractors','S1'),('Next, Kroger would standardise routine tasks across departments and use artificial intelligence to change how the work was done.','S6'),('announced the Artificial Intelligence (AI) Data Center Moratorium Act','S8')):
            if norm(w) not in N[s].replace('\u200b','').replace('\u2060',''): bad(f'{s} does not say: {w[:60]}')
        print(k,'of',len(Q),'quotations found in the copies')
for f in F: print('BAD',f)
print(len(Q),'quotations,',len(S),'sources,',len(RE),'lines of reasons'); print('count: '+('FAIL' if F else 'PASS')); sys.exit(bool(F))
