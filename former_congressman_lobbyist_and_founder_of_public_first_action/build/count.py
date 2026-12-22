"""python3 -IB build/count.py --check   adds up the reports again and looks for every quotation of this page."""
import csv,re
from pathlib import Path
P=Path(__file__).resolve().parents[1];rd=lambda n:list(csv.DictReader(open(P/n,encoding='utf-8'),delimiter='\t',quoting=csv.QUOTE_NONE))
R=rd('tables/reports_of_2026.tsv');C=rd('tables/clients.tsv');B=rd('tables/all_filings_of_2025_and_2026_that_name_stewart.tsv');Q=rd('tables/words.tsv');S={r['source_id']:r for r in rd('sources.tsv')};D=(P/'README.md').read_text(encoding='utf-8');L=(P/'LIMITS.md').read_text(encoding='utf-8')
def ok(c,w):
    if not c:raise SystemExit('count: FAIL '+w)
A={b['address']:b for b in B};ok(len(A)==len(B) and f'all {len(B)} filings' in D,'filings')
for r in R:
    b=A.get(r['address']);ok(b and int(float(b['amount_usd']))==int(r['usd']) and b['client'].upper()==r['client_as_filed'].upper() and '2013-2023' in r['stewarts_position_as_filed'],'report '+r['address']);ok(f"[${int(r['usd']):,}]({r['address']})" in D,'link '+r['address'])
ok(len(R)==15 and [c['name_on_the_card'] for c in C]==['Northrop Grumman','Salesforce','AI Policy Network','Alliance for Secure AI Action'],'clients')
for c in C:
    F=[r for r in R if r['name_on_the_card']==c['name_on_the_card'] and r['kind_of_sum']=='income of the firm'];ok(len(F)==3 and sorted(r['report'][:3] for r in F)==['1st','2nd','3rd'],'quarters '+c['name_on_the_card']);ok(f"| ${sum(int(r['usd']) for r in F):,} |" in D,'sum '+c['name_on_the_card'])
    z=[r for r in R if r['address']==c['last_report_of_2026']];ok(len(z)==1 and z[0]['report'].startswith('3rd') and (c['ended']=='yes')==('Termination' in z[0]['report']) and z[0]['registrant']==c['registrant'],'last report '+c['name_on_the_card'])
own=sum(int(r['usd']) for r in R if r['kind_of_sum']!='income of the firm');ok(f'${own:,} together' in D,'own reports');ok([c['name_on_the_card'] for c in C if c['ended']=='yes']==['Alliance for Secure AI Action'],'ended')
k=('NORTHROP GRUMMAN','OBO SALESFORCE','AI POLICY NETWORK','ALLIANCE FOR SECURE AI');n=len({b['client'] for b in B if b['year']=='2026' and not any(x in b['client'] for x in k)});ok(f'name {n} more clients' in D,'more clients');ok(not any(re.search('ANTHROPIC|PUBLIC FIRST',b['client'],re.I) for b in B),'a filing for Anthropic or Public First Action')
for q in Q:ok(q['address']==S[q['source_id']]['address'],'address');ok('"'+q['words']+'"' in D or '> '+q['words'] in D or (q['words'].startswith('Public First Action was founded') and '"'+q['words'][20:]+'"' in D) or (q['words'],q['source_id'])==('Chris Stewart, co-founder of Public First Action','S7'),'words '+q['words'][:50])
ok('for himself and Ms. Warren' in L,'two names');ok('announced $20 million for Public First Action on' in D and 'and another $20 million on' in D and 'section 2(d)' in D and 'No filing names Stewart as a lobbyist for Anthropic' in L,'text')
print(len(R),'reports,',len(B),'filings,',len(Q),'quotations');print('count: PASS')
