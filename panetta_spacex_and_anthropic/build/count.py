"""Holds this page against its tables.  python3 -IB build/count.py --check
With copies of the sources and the 30 reports in a folder (needs pdftotext): python3 -IB build/count.py --papers FOLDER"""
import csv,hashlib,html,json,re,subprocess,sys
from pathlib import Path
O=Path(__file__).resolve().parent.parent; F=[]; bad=F.append
def rows(n):
    L=[l.split('\t') for l in (O/n).read_text(encoding='utf-8').rstrip('\n').split('\n')]
    if any(len(r)!=len(L[0]) for r in L): bad(n+': a line with too few or too many cells'); return []
    return [dict(zip(L[0],r)) for r in L[1:]]
MO,RE,VO,Q=(rows('tables/'+n+'.tsv') for n in('the_money','the_reports','the_vote','quotations')); S=rows('sources.tsv'); T,LI=((O/n).read_text(encoding='utf-8') for n in('README.md','LIMITS.md')); Y=T+LI; AD={z['source_id']:z['address'] for z in S}
def need(w,t=T,k=1):
    if t.count(w)!=k: bad(f'{t.count(w)} times and not {k}: {w[:90]}')
fix=str.maketrans({'\u2019':"'",'\u2018':"'",'\u201c':'"','\u201d':'"','\u2013':'-','\u2014':'-','\ufb01':'fi','\ufb02':'fl','\ufb00':'ff'}); norm=lambda t:re.sub(r'[\s-]+','',t.translate(fix)).lower()
N={'C00858688':'Liccardo for Congress, his campaign','C00892901':'Innovation for Good PAC, his leadership PAC','C00893230':'Liccardo Victory Fund, the joint fund of the two'}
SCAN='None of the authorities under this section may be invoked to retaliate against a developer of those technologies that pose uniquely high risks of human harm-such as artificial intelligence-where the developer seeks, in good faith, to limit the deployment of the developer\'s technology to mitigate risk to United States citizens.'  # the amendment is a scan without text, read by eye
try:
    if [z['source_id'] for z in S]!=[f'S{i+1}' for i in range(26)] or [z['id'] for z in Q]!=[f'Q{i+1}' for i in range(65)] or any(z['source_id'] not in AD for z in Q): bad('ids of the sources or quotations')
    if len(RE)!=30 or len({r['report'] for r in RE})!=30 or sum(int(r['lines']) for r in RE)!=5109: bad('the 30 reports')
    for c in N:
        R=[r for r in RE if r['committee_id']==c]
        if not R or R[0]['since']!='2025-01-01' or R[-1]['until']!='2026-11-23' or any(r['committee']!=N[c] for r in R): bad('the days of '+c)
        import datetime as d
        for a,b in zip(R,R[1:]):
            if d.date.fromisoformat(a['until'])+d.timedelta(1)!=d.date.fromisoformat(b['since']): bad(f"a hole between {a['report']} and {b['report']}")
    for r in RE:
        if r['address']!=f"https://docquery.fec.gov/dcdev/posted/{r['report']}.fec" or not re.fullmatch('[0-9a-f]{64}',r['sha256']) or int(r['lines_with_anthropic'])!=sum(m['report']==r['report'] for m in MO): bad('report '+r['report'])
    H={'direct gift':(5,19000.0),'share of a gift to the joint fund':(6,24500.0),'whole gift to the joint fund, not added again':(3,25000.0),'gift of the PAC':(1,2000.0),'from his campaign to Anthropic, software':(4,431.48)}
    for k,v in H.items():
        x=[float(m['dollars']) for m in MO if m['how']==k]
        if (len(x),round(sum(x),2))!=v: bad(f'{k}: {len(x)}, {sum(x):.2f}')
    if any(m['how'] not in H or m['committee_id'] not in N or m['committee']!=N[m['committee_id']].split(',')[0] or m['report'] not in {r['report'] for r in RE if r['committee_id']==m['committee_id']} for m in MO): bad('a line of the money')
    G=[m for m in MO if m['how'] in('direct gift','share of a gift to the joint fund')]
    if len({m['giver'] for m in G})!=5 or {m['employer'] for m in G}!={'Anthropic PBC'} or (min(m['day'] for m in G),max(m['day'] for m in G))!=('2026-05-06','2026-07-22') or [m['day'] for m in MO if m['how']=='gift of the PAC']!=['2026-10-06']: bad('the five people or their days')
    s=f"${sum(float(m['dollars']) for m in G):,.0f}"; need(f'| Five people who list Anthropic as their employer | {s} | May 6 to July 22, 2026 |'); need(f'- **How the {s} came:** $19,000 directly and $24,500 as shares of three gifts to the joint fund ([every gift](')
    if s!='$43,500': bad('the sum')
    if sorted((v['side_of_the_sheet'],v['vote']) for v in VO)!=[('majority','no')]*25+[('majority','not recorded')]*5+[('minority','not recorded')]*8+[('minority','yes')]*16 or len({(v['side_of_the_sheet'],v['member']) for v in VO})!=54: bad('the vote')
except (KeyError,ValueError,IndexError,TypeError) as x: bad('a cell: '+repr(x)[:90])
for z in Q:
    if T.count(z['words'])!=1: bad(f"{z['id']} stands {T.count(z['words'])} times on the page")
    if z['source_id']=='S7' and z['words']!=SCAN: bad(z['id']+' is not in the copy of S7')
for w in ('# Rep. Jimmy Panetta wants SpaceX questioned because it restricted Starlink in Ukraine. When the Pentagon blacklisted Anthropic over limits of its own, his father backed Anthropic in court\n','what a former Secretary of Defense, his son in Congress and another congressman said about it.','## Both companies say that it was in the contract\n','| The contract | with the Pentagon | with the Air Force, for about 3,500 lines for Ukraine |','| The limit | The court:','| What the company did | It didn\'t give the limits up. | In October 2026:','([statement](https://www.spacex.com/updates#ukraine), December 23, 2026) |','([CBS News](https://www.cbsnews.com/news/ukraine-starlink-spacex-restriction-explanation/), December 23, 2026)','([opinion](https://media.cadc.uscourts.gov/opinions/docs/2026/09/26-1049-2194984.pdf), September 25, 2026) |','- **Before 2025:** in the [FEC\'s file of single gifts](',"SpaceX says that the Air Force had bought these lines, that they ran over Starlink, and that nobody had asked for drones:",'Then it lifted most of the limit:',"We haven't seen the contract itself.\n",'**The Air Force has spoken, too.** Its Secretary, Troy Meink, wrote to Senator Richard Blumenthal that SpaceX "complied with the terms of the contract". CNN has the letter, we have the sentence from [The Record](','both of December 24, 2026. The other side of it stands on the same two pages:','(The Record), and the Air Force and the Space Force doubt that a commercial contract is right for combat and are moving to the government\'s own network "as rapidly as practicable" (Türkiye Today).',"## The two cases aren't the same\n",'- **Ukraine says that its drones were part of the contract.**','- **It was a service in a war.** On the deaths in October 2026, the month in which the speed limit came,',"They were killed in Russia's attacks.",'- **Whether anybody in the government had a hand in it is disputed.** CBS News:','Elon Musk had written in October:',"Liccardo's release says, a week before SpaceX's statement:",'- **The father spoke against the punishment.** His brief says that the Pentagon may stop buying from a company.',"- **Jimmy Panetta isn't on Liccardo's bill.** He asks for service, testimony and an investigation. We found no word of his on Anthropic.","- **Liccardo's amendment was only for limits that protect Americans,** and his bill has waivers.",'Leon Panetta is a former Secretary of Defense. On April 22, 2026, he and the Institute for Security and Technology filed','(page 7)','- **What the court answered to that:**','(opinion, page 41)','(pages 10 and 11)','(page 20)',"on the son's own site:","On October 23, 2026, Jimmy Panetta's office published a [letter to Secretary Hegseth](",'He signed it with Representatives Fitzpatrick, Kaptur, Quigley and Costa and Senators Kelly, Tillis and Slotkin.','- **On who decides:**','- **On the law:**','His release says what this law does.','- **The same law and Anthropic:**',"on Anthropic, and his amendment was to this law.","- **What the letter isn't:** it asks for service and not for a punishment.",'On December 24, 2026, he [wrote on X](',') (a link to a news story stood below it):','the same day. The parts about the two systems:','He led [another letter of October 23](',', for an investigation, with Ro Khanna and Jimmy Panetta:','| | March 2026, Anthropic | December 2026, SpaceX |','| He put in | an amendment against it | a bill for it |','([March 4](','([December 16](','([March 2](','he said on March 2. This is','it was about one law, the Defense Production Act:','It [failed, 16 to 25](',"on March 4. All 16 were on the minority's side of the sheet and all 25 on the majority's, 13 weren't recorded ([every name](",'**The bill of December 16,** with Joe Neguse, Marilyn Strickland, Mary Gay Scanlon and Everton Blair Jr.:','So the bans start on the day that the bill becomes law, and the commission reports 6 months and a year later.',"We searched every line of the 30 reports of Liccardo's three committees (his campaign, his leadership PAC and the joint fund of the two) from January 1, 2025 to November 23, 2026.","| Anthropic's own PAC | $2,000 | October 6, 2026 |",'| People who list SpaceX, Starlink, Tesla or xAI | none in the reports | |',"- **The days:** all of it came after his speech of March 4. A day isn't a reason, and we have no paper that says that he did anything for it.",'for his first election (3,850 lines of his campaign, November 2023 to December 2024) nobody lists Anthropic. One person lists SpaceX, with $250 on May 6, 2024, and one lists Tesla, with 18 gifts, $825 together.','- **The other way:** his campaign paid Anthropic $431.48 for software in four payments.',"- **The super PAC on the other AI side endorsed Liccardo, too.** That's Leading the Future, with money from the investors Andreessen Horowitz and from OpenAI's president, among others ([AI Money Watch](",'), a project of Demand Progress). The same site says of him: "','- **It paid for ads for Jimmy Panetta.** Think Big, a super PAC of Leading the Future, reports $599,280.17 of ads for him in May 2026, and $288,113.55 for Marilyn Strickland, who is on the bill, on July 22 and 23, 2026 ([our table](','out of its reports 1986310 and 2014388). The side of Public First Action reports no ad for either of them. Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21.','money can\'t be used to influence elections. ([February](','- **No finding of the commission ends them by itself.**','or an emergency justified it.','No filing says whose money the group passed on.','- **California, August 27, 2026.** The federal judge there sided with Anthropic on most points ([order](','That case is about the ban for all federal offices and about the label under 10 U.S.C. 3252.','- **Washington, September 25, 2026.** The appeals court there sided with the Pentagon, two judges against one ([opinion](','There were two cases, under two laws, and they ended in two ways.','Neither one was the last word. [Anthropic\'s prospectus](','The brief of Leon Panetta was for the case in Washington.','Claude, which is made by Anthropic, read the papers and wrote this page. Anthropic is one of the two companies.'):
    need(w,k=2 if w.startswith('([December 16]') else 1)
for w in ('**Who approved the limit in Ukraine.** SpaceX says that it set the speed limit itself.','**The contract with the Air Force.**',"**The Air Force's letter itself.** We haven't read it. Two news sites print its sentence on the contract after CNN. Who at SpaceX decided on the limit is still open, says Senator Blumenthal.",'**That Jimmy Panetta stood up for Anthropic,**',"**That he is on Liccardo's bill.** He isn't.",'**That a gift was a thank-you.**','**Everybody who gave.** A campaign has to name a giver only above $200','**That the bill names SpaceX.** Neither the bill nor the release names a company as a covered provider. The bill says what one is.',"It's his brief and the institute's, and their lawyers signed it.",'**What came after the two rulings.** Both sides went on, each one against the ruling that it lost.','**That one of the two companies was right.**'): need(w,LI)
bare=re.sub(r'\]\([^)]*\)',']',Y); D='(?:January|February|March|April|May|June|July|August|September|October|November|December)'
if set(re.findall(D+r' \d\d?(?:, 20\d\d)?\b',bare))!={'December 24, 2026','December 23, 2026','April 22, 2026','October 23','October 23, 2026','May 6, 2024','December 16','March 4','March 2','May 6','July 21','July 22','July 22, 2026','January 3, 2027','October 6, 2026','January 1, 2025','November 23, 2026','September 25, 2026','August 27, 2026','November 18, 2026'} or set(re.findall(D+r' 20\d\d\b',bare))!={'October 2026','May 2026','March 2026','December 2026','November 2023','December 2024'}: bad('a day on the page')
if set(re.findall(r'\$[\d,.]*\d',bare))!={'$43,500','$19,000','$24,500','$2,000','$431.48','$200','$250','$825','$599,280.17','$288,113.55','$20'}: bad('a sum on the page')
for z in S:
    if '('+z['address']+')' not in Y: bad('source without a link: '+z['source_id'])
    if not re.fullmatch('[0-9a-f]{64}',z['sha256_of_the_saved_file']): bad('hash of '+z['source_id'])
for a in re.findall(r'\]\(([^)\s]+)\)',Y):
    if a.startswith('http'):
        if a not in AD.values(): bad('address '+a)
    elif a!='CARD.png' and not (O/a).exists(): bad('no file '+a)
if '--papers' in sys.argv:
    have={hashlib.sha256(p.read_bytes()).hexdigest():p for p in Path(sys.argv[sys.argv.index('--papers')+1]).rglob('*') if p.is_file()}; G={z['source_id']:have.get(z['sha256_of_the_saved_file']) for z in S}|{r['report']:have.get(r['sha256']) for r in RE}
    for i,p in G.items():
        if not p: bad('no copy of '+i)
    if all(G.values()):
     try:
        C={}; m=0
        def text(i,s=''):
            if (i,s) not in C:
                p=G[i]
                if p.suffix=='.pdf': t=subprocess.run(['pdftotext','-layout',str(p),'-'],capture_output=True,text=True).stdout
                elif p.suffix=='.json':
                    j=json.loads(p.read_text(encoding='utf-8'))
                    if isinstance(j,list): j=next(x for x in j if x.get('title')=='Starshield and Starlink in Ukraine'); t=json.dumps(j,ensure_ascii=False)
                    else: j=j.get('tweet') or j.get('status') or j; t=j['text']+'\n'+j['url']+'\n'+j['created_at']
                else: t=html.unescape(re.sub(r'<[^>]+>',s,re.sub(r'(?is)<(script|style)\b.*?</\1>',' ',p.read_text(encoding='utf-8',errors='replace'))))
                C[i,s]=t
            return C[i,s]
        def eq(what,x,y):
            global m
            m+=1
            if x!=y: bad(f'{what}: {str(x)[:80]} on the page, {str(y)[:80]} in the paper')
        k=0; M_={}
        for z in Q:
            i=z['source_id']; M_.setdefault(i,norm(text(i)))
            if i=='S7': eq('the amendment is a scan without text','',M_[i].replace('\x0c','')); continue
            if norm(z['words']) in M_[i]: k+=1
            else: bad(z['id']+' is not in the copy of '+i)
        print(k,'of',len(Q),'quotations found in the papers, 1 stands in a scan')
        for i in('S1','S2'): eq('address and day of '+i,(AD[i],True),(text(i).split('\n')[-2],'Dec 24' in text(i).split('\n')[-1] and text(i).endswith('2026')))
        P=[re.sub(r'\s+',' ',p) for p in text('S3').split('\f')]
        for w,n in(('reveal its true purpose','7'),("company change its",'10'),('product or its values','11'),('enjoin the Government',  '20')): eq('page of '+w,n,next(p.strip().split(' ')[-1] for p in P if w in p.translate(fix) and ('CONCLUSION' in p or n!='20')))
        P=list(csv.DictReader(text('S15').splitlines(),delimiter='\t',quoting=csv.QUOTE_NONE)); w_=lambda x:[r for r in P if re.search(x,' '.join((r['employer'],r['occupation'],r['name'])),re.I)]; eq('the file of 2023 and 2024',(3850,3850,'20231130','20241230',0,[('SPACEX','250','05062024')],0,(1,18,825.0)),(len(P),len({r['sub_id'] for r in P}),min(r['transaction_dt'][4:]+r['transaction_dt'][:4] for r in P),max(r['transaction_dt'][4:]+r['transaction_dt'][:4] for r in P),len(w_('anthropic')),[(r['employer'],r['transaction_amt'],r['transaction_dt']) for r in w_('space ?x|space expl|starlink')],len(w_(r'\bx\.?ai\b|neuralink')),(len({r['name'] for r in w_('^tesla')}),len(w_('^tesla')),sum(float(r['transaction_amt']) for r in w_('^tesla')))))
        t=re.sub(r'\s+',' ',text('S14',' ')); eq('the names on the letter to the Pentagon',True,all(w in t for w in('Jimmy Panetta (CA-19)','Brian Fitzpatrick','Marcy Kaptur','Mike Quigley','Jim Costa','Mark Kelly','Thom Tillis','Elissa Slotkin','October 23, 2026')))
        eq('about 3,500 lines',True,'about 3,500 Starshield Roaming lines for Ukraine' in text('S12')); eq('the names under the letter',True,bool(re.search(r'Sam T\. Liccardo\s+Jimmy Panetta\s+Ro Khanna',text('S9')))); eq('day of the letter',True,text('S9').strip().startswith('October 23, 2026'))
        t=re.sub(r'\s+',' ',text('S10',' ')); eq('the names on the bill',True,all(w in t for w in('Joe Neguse','Marilyn Strickland','Mary Gay Scanlon','Everton Blair Jr.','December 16, 2026')) and 'Panetta (CA' not in t)
        for i,w in(('S5','March 2, 2026'),('S6','March 4, 2026')): eq('day of '+i,True,w in re.sub(r'\s+',' ',text(i,' ')))
        t=re.sub(r'\s+',' ',text('S11')); eq('the court',True,'Decided September 25, 2026' in t and 'HENDERSON, Circuit Judge, dissenting' in t); eq('page 41 of the court','42',next(p.split() for p in text('S11').split('\f')[1:] if 'Consider the timeline' in p)[0]); eq('the day of SpaceX',True,'"date": "2026-12-23"' in text('S12')); eq('the day at CBS',True,'December 23, 2026' in text('S13'))
        a,b=(re.sub(r'\s+',' ',text(i,' ')).translate(fix) for i in('S16','S17')); eq('the letter in The Record',(True,)*4,tuple(w in a for w in('December 24th, 2026','Air Force Secretary Troy Meink','Meink wrote that SpaceX "complied with the terms of the contract," CNN reported','a letter to Blumenthal')))
        eq('the letter in Türkiye Today',(True,)*4,tuple(w in b for w in('December 24, 2026','Air Force Secretary Troy Meink wrote to Sen. Richard Blumenthal that SpaceX had "complied with the terms of the contract," according to a letter obtained by CNN','The Air Force and Space Force questioned whether the commercial contract is "appropriate" for "dynamic combat operations"','We still have not been told who at SpaceX made the decision')))
        A=list(csv.DictReader(text('S20').splitlines(),delimiter='\t',quoting=csv.QUOTE_NONE)); eq('the ads for the two',[('Jimmy Panetta','Think Big','1986310','2026-05-19','2026-05-19','599280.17'),('Marilyn Strickland','Think Big','2014388','2026-07-22','2026-07-23','288113.55')],[(n,*sorted({r['super_pac'] for r in R}),*sorted({r['report'] for r in R}),min(r['day'] for r in R),max(r['day'] for r in R),f"{sum(float(r['dollars']) for r in R):.2f}") for n in('Jimmy Panetta','Marilyn Strickland') for R in [[r for r in A if r['name']==n]]]); eq('for or against, and whose side',({('for','Leading the Future')},False),({(r['for_or_against'],r['side']) for r in A if r['name'] in('Jimmy Panetta','Marilyn Strickland')},any('Liccardo' in r['name'] for r in A)))
        a=re.sub(r'\s+',' ',text('S19',' ')).translate(fix); eq('Leading the Future at AI Money Watch',(True,)*4,tuple(w in a for w in('affiliated super PACs ( Think Big PAC','Andreessen Horowitz (a16z)','Greg Brockman , OpenAI co-founder and president','A project of Demand Progress'))); eq('the gift',True,'Anthropic is contributing $20 million to Public First Action' in re.sub(r'\s+',' ',text('S21',' ')))
        t=re.sub(r'\s+',' ',text('S23',' ')); eq('the bill',(True,)*4+(False,)*3,('December 16, 2026' in t,'since February 24, 2022' in t or 'on or after February 24, 2022' in t,'Not later than 7 days after the date on which a waiver is issued' in t,'upon enactment into law of a joint resolution approving a covered agreement' in t)+tuple(w in t.lower() for w in('spacex','starlink','within 3 days')))
        eq('who is on the bill',['Auchincloss','Blair','Cisneros','Kamlager-Dove','Neguse','Pou','Scanlon','Strickland'],sorted(x for x in re.findall(r'<fullName>Rep\. ([^,<]+),',G['S24'].read_text(encoding='utf-8')) if x!='Liccardo')); eq('three days in the release',True,'within 3 days' in re.sub(r'\s+',' ',text('S10',' '))); eq('July 21',True,'Jul 21, 2026' in re.sub(r'\s+',' ',text('S22',' ')) and 'cannot be used to influence the election of any candidate' in re.sub(r'\s+',' ',text('S22',' ')))
        V=[]
        for l in text('S8').split('\n'):
            for x in re.finditer(r'((?:Chairman|Ranking Member|Mrs?\.|Ms\.)(?: \S+)+)\s{2,}X(?=\s|$)',l):
                a='majority' if x.start()<20 else 'minority'; p=x.end()-1; V.append((a,x[1],min((abs(q-p),v) for q,v in((30,'yes'),(40,'no'),(50,'not recorded')))[1] if a=='majority' else min((abs(q-p),v) for q,v in((82,'yes'),(88,'no'),(98,'not recorded')))[1]))
        eq('the vote',sorted((v['side_of_the_sheet'],v['member'],v['vote']) for v in VO),sorted(V)); eq('the result',True,'NOT AGREED TO (16-25)' in text('S8') and 'FC-244' in text('S8'))
        W=[]; n=0; sp=re.compile(r'space ?x|space exploration|starlink|starshield|tesla|\bx\.?ai\b|neuralink|\bmusk\b',re.I); u=lambda x:f'{x[:4]}-{x[4:6]}-{x[6:]}'
        for r in RE:
            L=[[c.strip().strip('"') for c in l.split('\x1c')] for l in G[r['report']].read_text(encoding='latin-1').rstrip('\n').split('\n')]; h=L[1]; a,b=(h[15],h[16]) if h[0] in('F3N','F3A') else (h[13],h[14]); n+=len(L)
            A=[x for x in L if re.search('anthropic',' '.join(x),re.I)]; eq('head of '+r['report'],(r['committee_id'],r['since'],r['until'],r['lines'],r['lines_with_anthropic']),(h[1],u(a),u(b),str(len(L)),str(len(A))))
            if any(sp.search(' '.join(x)) for x in L): bad('a line with SpaceX and the others in '+r['report'])
            W+=[(u(x[19]),x[20],x[6] or f'{x[8]} {x[7]}',x[23] if x[0][:2]=='SA' else '',x[24] if x[0][:2]=='SA' else '',h[1],x[0],x[2],r['report'],x[0]=='SA12' and x[42]=='X') for x in A]
        eq('every line with Anthropic',sorted((x['day'],x['dollars'],x['giver'],x['employer'],x['occupation'],x['committee_id'],x['line'],x['transaction'],x['report'],x['how'].startswith('share')) for x in MO),sorted(W)); print(n,'lines of the 30 reports searched,',m,'entries read again in the papers')
     except (KeyError,ValueError,TypeError,IndexError,AttributeError,StopIteration) as x: bad('a paper: '+repr(x)[:120])
print(len(Q),'quotations,',len(S),'sources,',len(RE),'reports,',len(VO),'names on the vote')
for x in F[:30]: print('FAULT',x)
print('count: FAIL' if F else 'count: PASS'); sys.exit(1 if F else 0)
