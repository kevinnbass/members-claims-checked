"""Rebuilds the tables of this page from the committees' own electronic reports.

    python3 build/extract.py --reports <folder with the 46 .fec files of tables/reports.tsv> [--out tables]

Every report is at https://docquery.fec.gov/dcdev/posted/<filing>.fec . Only the newest version of each report counts.
A line counts when its employer box names one of the two companies, in any spelling met in the reports. A line marked as a memo (X) is a share of a gift to a joint fundraising committee. All others are direct gifts.
The program also looks for the two names in the occupation and memo boxes and for refunds to the same people, and prints what it finds."""
import argparse,csv,re,sys
from decimal import Decimal as D
from pathlib import Path
H=Path(__file__).resolve().parent.parent;S=chr(28)
p=argparse.ArgumentParser();p.add_argument('--reports',required=True);p.add_argument('--out',default=str(H/'tables'));a=p.parse_args()
NAME={'Anthropic':re.compile(r'(?i)^an[a-z]{0,2}t[a-z]{0,2}r[a-z]{0,2}o?p[a-z]{0,3}c?( pbc|,? inc\.?)?$'),'Nvidia':re.compile(r'(?i)\bn\s?v\s?i?\s?[dt]\s?i?\s?a\b|mellanox')}
LOOSE=re.compile(r'(?i)an[a-z]{0,2}t[a-z]{0,2}r[a-z]{0,2}o?pi?c|n\s?v\s?i\s?d\s?i\s?a|mellanox');NOT=re.compile(r'(?i)philanthrop|anthropo')
def company(e):
    return next((k for k,r in NAME.items() if r.search(e.strip()) and not NOT.search(e)),'')
R=list(csv.DictReader(open(H/'tables/reports.tsv'),delimiter='\t'));L={'DSCC':[],'NRSC':[]};B=[];other=[]
for r in R:
    T=(Path(a.reports)/(r['filing']+'.fec')).read_bytes().decode('utf-8','replace').split('\n');n=0;par={};mine=[]
    for i,l in enumerate(T,1):
        if l[:2]=='SA':
            n+=1;f=[x.strip().strip('"').strip() for x in l.rstrip('\r').split(S)];f+=['']*(46-len(f));par[f[2]]=f[6];c=company(f[23])
            if c:mine.append((i,c,f))
            elif LOOSE.search(NOT.sub('',' '.join((f[6],f[23],f[24],f[43])))):other.append((r['committee'],r['filing'],i,f[6] or f[7]+', '+f[8],f[23],f[24],f[20]))
        elif l[:4]=='SB28':f=[x.strip().strip('"').strip() for x in l.split(S)];B.append((f[7].upper(),f[8].upper().split(' ')[0],r['committee'],r['filing'],i))
    if n!=int(r['receipt_lines']):sys.exit(f"report {r['filing']}: {n} receipt lines, not {r['receipt_lines']}")
    for i,c,f in mine:
        x=f[42].upper()=='X';L[r['committee']].append((c,'share of a joint fund' if x else 'direct',f[7].title()+', '+f[8].title(),f[14].title(),f[15],f'{f[19][:4]}-{f[19][4:6]}-{f[19][6:]}',f'{D(f[20]):.2f}',f[23],f[24],r['filing'],i,f[0],par.get(f[3],'?') if x else '',f[43]))
h='company cut name city state date amount employer_as_filed occupation_as_filed filing line_of_the_file line_type joint_fund memo_text'.split()
for c,n in(('DSCC','lines'),('NRSC','lines_nrsc')):
    with open(Path(a.out)/(n+'.tsv'),'w') as o:o.write('\t'.join(h)+'\n'+''.join('\t'.join(map(str,x))+'\n' for x in sorted(L[c],key=lambda x:(x[0],x[1],x[2].upper(),x[5],x[9],x[10]))))
who={(x[2].split(', ')[0].upper(),x[2].split(', ')[1].upper().split(' ')[0]) for c in L for x in L[c]}
print('lines',{c:len(L[c]) for c in L},'| refunds to people of the same name',[b for b in B if b[:2] in who],'\nthe two names in another box, not counted:');[print('  ',*x,sep=' | ') for x in other]
