"""September 2026 and all of 2025 by the date on which the joint fund received the gift. Reads LINES.tsv and FUND_DATES.tsv of this folder (or LINES.tsv at the path given)."""
import csv,sys
from decimal import Decimal as D
from pathlib import Path
H=Path(__file__).resolve().parent;rd=lambda p:list(csv.DictReader(open(p,encoding='utf-8'),delimiter='\t'));L=rd(sys.argv[1] if len(sys.argv)>1 else H/'LINES.tsv');F=rd(H/'FUND_DATES.tsv')
def total(co,p):
    a=sum(D(r['signed_usd']) for r in L if r['company']==co and r['kind']!='joint' and r['month'].startswith(p))
    b=sum(D(r['signed_usd']) for r in F if r['company']==co and (r['date_of_receipt_by_the_fund'] or r['date_on_the_recipients_report']).startswith(p.replace('-','')))
    return a+b
A=[r for r in F if r['company']=='Anthropic'];n=lambda f:sum(1 for r in A if f(r));s=lambda f:sum(D(r['signed_usd']) for r in A if f(r));f,m=(lambda r:r['date_of_receipt_by_the_fund'][:6]),(lambda r:r['date_on_the_recipients_report'][:6])
got=[total('Anthropic','2026-09'),total('Anthropic','2025'),total('Jane Street','2026-09'),len(A),n(lambda r:r['match']=='same date'),n(lambda r:not f(r)),n(lambda r:f(r)=='202609'!=m(r)),s(lambda r:f(r)=='202609'!=m(r)),n(lambda r:f(r) and f(r)!='202609'==m(r)),s(lambda r:f(r) and f(r)!='202609'==m(r))]
want=[D('1461556.44'),D('455537.12'),D('243500'),638,404,20,15,D(63000),4,D(20000)]
print('fund dates: PASS' if got==want else f'fund dates: FAIL {got}');sys.exit(got!=want)
