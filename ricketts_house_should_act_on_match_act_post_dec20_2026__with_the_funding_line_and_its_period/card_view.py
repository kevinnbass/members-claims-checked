"""Turn a single study projection into reproducible display strings and pixels."""
from datetime import date, datetime, timedelta, timezone
import csv
import io
import reconcile
from io import BytesIO
import re
import amounts
import art

GIFT_COLUMNS = ('category since cutoff reporting_side reported_usd direct_campaign_usd direct_leadership_usd '
                'joint_whole_usd joint_campaign_usd joint_leadership_usd joint_party_usd joint_other_usd '
                'joint_pending_usd additional_campaign_share_usd additional_leadership_share_usd payer_only_usd '
                'own_campaign_usd own_leadership_usd own_usd recipient_ids joint_ids other_ids source_rows').split()
AD_COLUMNS = ('source_type spender spender_id kind basis amount_usd start end_date cutoff position label '
              'speech_ask source_rows').split()
RECORD_COLUMNS = ('record_id category component usd date committee_id committee source_key source_line '
                  'filing transaction original_line link').split()
SOURCE_COLUMNS = ('source_key sha256 public_url').split()
MEMBER_COLUMNS = 'member_key bioguide name office state party post_id post_url posted_utc'.split()
DETAIL_COLUMNS = {'accounting':reconcile.ACCOUNTING_COLUMNS, 'citations':reconcile.CITATION_COLUMNS,
                  'qualifications':reconcile.QUALIFICATION_COLUMNS}
RECOUNT_COLUMNS = reconcile.RECOUNT_COLUMNS
CENT = amounts.money_cents


def select(row, keys):
    return {k:row[k] for k in keys}


def projection(bundle,layout):
    """Select the member's evidence. Never collect, combine or rerank releases."""
    m=select(bundle['member'],MEMBER_COLUMNS)
    refs=[select(r,RECORD_COLUMNS) for r in bundle['records'] if r['category']!='target']
    used={r['source_key'] for r in refs}
    details={name:[select(r,columns) for r in bundle[name]] for name,columns in DETAIL_COLUMNS.items()}
    view=dict(member=m,layout=layout, employee_only=tuple(bundle['gifts'])==('employee',),
                gifts=[select(row,GIFT_COLUMNS) for row in bundle['gifts'].values()],
                ads=[select(r,AD_COLUMNS) for r in bundle['ads']], records=refs,
                sources=[select(s,SOURCE_COLUMNS) for s in bundle['sources'] if s['source_key'] in used],**details)
    reconcile.recount(view)
    return view


def table(rows, keys):
    """Write explicit UTF-8 columns in the same order in the tool and the portable copy."""
    out=io.StringIO()
    writer=csv.DictWriter(out, fieldnames=keys, delimiter='\t', lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def evidence(view):
    components=reconcile.recount(view)
    fields={'gifts':GIFT_COLUMNS, 'ads':AD_COLUMNS,
            'records':RECORD_COLUMNS,'sources':SOURCE_COLUMNS,**DETAIL_COLUMNS}
    tables={('DATA' if key=='gifts' else key.upper())+'.tsv':table(view[key],columns)
            for key,columns in fields.items()}
    tables['RECOUNT.tsv']=table(components,RECOUNT_COLUMNS)
    return tables


def documents(view,spec):
    return {**evidence(view),
            'CAPTION_FACTS.txt':facts(view,spec).encode(),
            'README.md':readme(view,spec).encode()}


def usd(cents):
    if not isinstance(cents,int):
        raise ValueError('integer cents required')
    n,c=divmod(abs(cents),100)
    return ('−' if cents<0 else '')+f'${n:,}'+(f'.{c:02d}' if c else '')


def when(s):
    d=date.fromisoformat(s)
    month=('Jan.','Feb.','March','April','May','June','July','Aug.','Sept.','Oct.','Nov.','Dec.')[d.month-1]
    return f'{month} {d.day}, {d.year}'


def categories(data):
    rows=[dict(r, member_key=data['member']['member_key'],bioguide=data['member']['bioguide']) for r in data['gifts']]
    return amounts.validate_gifts(rows,employee_only=data['employee_only'])


def formatted(r, key='own'):
    return usd(CENT(r[key+'_usd']))


def lead(data):
    """R-355 compares individual supported categories. An order or an ask is never a lead."""
    gifts=categories(data)
    options=[(CENT(gifts[k]['own_usd']),k,gifts[k]) for k in gifts]
    for ad in data['ads']:
        mode=ad_type(ad)
        if mode in ('invoice','for','against'):
            options.append((CENT(ad['amount_usd']),mode,ad))
    return max(options,key=lambda choice:choice[0])


def record_text(view):
    """Distinguish the gift recipient, the reporting side and the date of each check."""
    lines=list(view['layout']['detail'])
    bio=view['member']['bioguide']
    for cat,r in categories(view).items():
        since,until=when(r['since']),when(r['cutoff'])
        titles={
            'employee':f"People whose employer was listed as Anthropic · Gifts since {since} · Reports received through {until}.",
            'pac':f"AnthroPAC · Payments dated {since} through {until}.",
            'lobbyist':f"Personal gifts reported by Anthropic lobbyists on LD-203 · {since} through {until}."
        }
        lines.append(titles[cat])
        campaign='two campaign committees' if bio=='M001243' and cat=='employee' else 'the campaign committee'
        labels=[
            ('direct_campaign',f'Direct to {campaign}'),
            ('direct_leadership','Direct to the leadership PAC'),
            ('joint_campaign',f'Joint share allocated to {campaign}'),
            ('joint_leadership','Joint share allocated to the leadership PAC'),
            ('additional_campaign_share','Separate campaign allocation already counted'),
            ('additional_leadership_share','Separate leadership allocation already counted'),
            ('own_campaign',('Two campaign committees' if campaign.startswith('two') else 'Campaign committee')+', including allocated shares'),
            ('own_leadership','Leadership PAC, including allocated shares'),
            ('own','This category at the member’s own committees'),
            ('joint_party','Separate allocation to party committees'),
            ('joint_other','Separate allocation to other recipients'),
            ('joint_pending','Joint proceeds still unallocated'),
            ('payer_only','Payment reported by the payer alone, outside the receipt count (payer_only_usd)')]
        for k,label in labels:
            if k=='own' and not CENT(r['own_usd']):
                label='Committee receipts counted on this basis'
            if k=='direct_campaign' and cat=='employee' and bio=='B001288':
                label='Outside the joint fund, via ActBlue'
            if k=='payer_only' and cat=='employee':
                label='Additional earmark itemized only by the conduit (payer_only_usd), delivery unknown'
            if CENT(r[k+'_usd']) or k=='own':
                lines.append(f"{label} · {formatted(r,k)}.")
    for ad in view['ads']:
        lines.append(ad_description(ad))
    return lines


def facts(data,spec):
    m=data['member']
    lines=[f"{m['name']}, {m['office']} · {m['party']}-{m['state']}.",spec['amount']+' · '+spec['label'],
           *([spec['funding']] if spec.get('funding') else []),spec['subtitle']]
    lines.extend(part['label']+(' · '+part['value'] if part['value'] else '') for part in spec['rows'])
    lines.extend((spec['note'],spec['source']))
    return '\n'.join(lines)+'\n'


# Where a newer card of the same member stands, by the post that this card answers.
NEWER = {
    '2134632090746462622': ('A newer card of the same count, with the line on what Anthropic announced for Public First Action, stands',
                            'cotton_chip_security_act_in_senate_package_post_dec20_2026__with_the_funding_line'),
    '2134675507555758548': ('A newer card of the same count, with the line on what Anthropic announced for Public First Action, stands',
                            'ricketts_house_should_act_on_match_act_post_dec20_2026__with_the_funding_line_and_its_period'),
    '2134673768257568975': ('A newer card leaves out the $3,500 that the campaign marked for refund and shows $53,000. It stands', 'GM3')}


def finding(data):
    """The title: what was found, with its size, in the words of the card."""
    value,mode,row=lead(data)
    name=data['member']['name']
    if mode=='invoice':
        return f"{row['spender']}’s TV buys grouped under {name} come to {usd(value)} in gross station invoices"
    if mode=='for':
        return f"{row['spender']} reported {usd(value)} in independent expenditures for {name}"
    if mode!='employee':
        raise ValueError('no title for this measure')
    campaign,pac=(CENT(row[k+'_usd']) for k in ('own_campaign','own_leadership'))
    where=('two campaign committees' if data['member']['bioguide']=='M001243' else 'campaign') if campaign else ''
    where+=(' and ' if where and pac else '')+('leadership PAC' if pac else '')
    # For some gifts another filing lists another employer. Then the title says only what the committees reported.
    if any(a['category']=='employee' and 'employer_conflict' in a['tags'] and a['treatment']=='included' for a in data['accounting']):
        return f"{name}’s {where} reported {usd(value)} in gifts with Anthropic as the employer"
    return f"People who list Anthropic as their employer gave {usd(value)} to {name}’s {where}"


def page_head(data,spec):
    """What a reader sees first: the finding, the card, its amounts, the tables, the sources, the check and the limits."""
    m=data['member']
    label=spec['label'].replace('\n',', ')
    until=[r for r in data['gifts'] if r['category']=='employee'][0]
    filings=[]
    for c in data['citations']:
        if c['public_url'].startswith('https://docquery.fec.gov/') and c['public_url'] not in filings:
            filings.append(c['public_url'])
    hosts={c['public_url'].split('/')[2] for c in data['citations'] if c['public_url']}
    shown=', '.join(f"[{u.rsplit('/',1)[1].removesuffix('.fec')}]({u})" for u in filings[:8])
    more=f" and {len(filings)-8} more" if len(filings)>8 else ''
    other=[text for host,text in (('lda.gov','the lobbyists’ own reports of their gifts (LD-203) at lda.gov'),
                                  ('files.fcc.gov','the stations’ public files at fcc.gov')) if host in hosts]
    posted=str(datetime.fromisoformat(m['posted_utc'].replace('Z','+00:00')).astimezone(timezone(timedelta(hours=-6))).date())
    newer=NEWER.get(m['post_id']) if not spec.get('funding') else None
    return [
        '# '+finding(data), '',
        f"![{m['name']}, {spec['amount']}: {label}](CARD.png)", '',
        *([f"{newer[0]} [here](../{newer[1]}/README.md).", ''] if newer else []),
        '| On the card | Amount |', '|---|---:|',
        f"| **{label}** | **{spec['amount']}** |",
        *[f"| {r['label'].replace(chr(10),' ')} | {r['value']} |" for r in spec['rows']], '',
        ' '.join(x.replace('\n',' ').strip() for x in (spec['subtitle'],spec['note']) if x), '',
        f"The card answers [a post of {when(posted)}]({m['post_url']}) by {m['name']} ({m['office']}, {m['party']}-{m['state']}). "
        f"Gifts are counted since {when(until['since'])}, in reports received through {when(until['cutoff'])}.", '',
        '- **The tables behind the card:** [the sums](DATA.tsv), [every gift, counted once](ACCOUNTING.tsv), [the lines behind them](RECORDS.tsv), '
        '[where each line stands in its filing](CITATIONS.tsv), [the same sums counted again](RECOUNT.tsv)'
        +(' and [the ads](ADS.tsv)' if data['ads'] else '')+'.',
        f"- **The sources:** reports filed with the Federal Election Commission: filings {shown}{more}."
        +(f" Also {' and '.join(other)}." if other else '')
        +(' Other pages that a line rests on are named beside it.' if hosts-{'docquery.fec.gov','lda.gov','files.fcc.gov'} else '')
        +' The address of every line is in [CITATIONS.tsv](CITATIONS.tsv), the hash of every saved file in [SOURCES.tsv](SOURCES.tsv).',
        '- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). '
        'It checks every file, counts every amount again, draws the card and compares it. The last line is the hash of `CARD.png`.',
        f"- **What it does not show:** a payment to {m['name']} in person: a gift to a committee is none. Why anyone gave. "
        'A statement by Anthropic: the employer is the one listed in the filings, and the money is the givers’ own.'
        +(' That a particular ad was paid for by a particular donor.' if data['ads'] else '')
        +(' That an invoice was paid, or what was said on the air.' if lead(data)[1]=='invoice' else ''),
        '- **Who made it:** scripts and AI models. Not checked by a person.', '',
        'The full account of the count follows.']


def readme(data,spec):
    m=data['member']
    limits=[]
    for note in data['qualifications']:
        dates=when(note['since'])
        if note['cutoff']!=note['since']:
            dates+=' through '+when(note['cutoff'])
        pointers=', '.join(i.strip() for i in note['record_ids'].split(','))
        limits.extend([f"### {note['measure']} · {dates}",'',
                       note['qualification'].strip(),'',
                       'Evidence in RECORDS.tsv and CITATIONS.tsv · '+pointers,''])
    return '\n'.join([
        *page_head(data,spec), '',
        *(['This version adds the funding line to the picture, directly under the big amount.'
           +(' Its foot now gives the period of the PAC’s receipts and spending, July 1, 2025–Nov. 23, 2026, and the amount the PAC had received from Public First Action by the ad date: $50,000 by Feb. 13, 2026.' if spec.get('source_strong') else ''), ''] if spec.get('funding') else []),
        '## What the picture counts', '',
        spec['amount']+' · '+spec['label'].replace('\n',' · '), '',
        *([spec['funding'].replace('\n',' '), ''] if spec.get('funding') else []),
        spec['subtitle'].replace('\n',' '), '',
        *['- '+line for line in record_text(data)], '',
        'Campaign committees and leadership PACs file separately. A traced joint share is already included in the recipient amount. '
        'Allocations to parties, other recipients and unallocated joint proceeds stay outside it. A committee receipt establishes no personal payment or motive. '
        'The filings identify the individual contributors and their listed employers.', '',
        *(['An LD-2 filing links a lobbyist to the client for a particular quarter. LD-203 lists personal contributions reported by that lobbyist. '
           'A zero describes the count under that reporting rule and date limit.', ''] if not data['employee_only'] else []),
        *(['Station labels, orders, invoices, video content and independent expenditures have distinct sources. '
           'The evidence traces no particular ad to a donor.', ''] if data['ads'] else []),
        '## Dated qualifications', '', *limits,
        '## How to repeat the count', '',
        '1. Start in ACCOUNTING.tsv. Group by member, category and gift_key. Read the donor, recipient, treatment, tags and reason. '
        'Each allocation_id contributes signed_usd once. An adjustment reduces the original component. '
        'Rows marked excluded contribute zero, including when a filing shows a face amount.',
        '2. Within each group follow gross_record_ids and record_ids into RECORDS.tsv, then use the same record_id in CITATIONS.tsv. '
        'The gross references can repeat across recipients. The recipient memos, amended reports and supporting notices document the count. '
        'Adding the amounts of the references would double count some gifts.',
        '3. Sum the signed rows by bucket. For each recipient include direct gifts, allocated joint shares and separate allocations once. '
        'Add the campaign and leadership amounts to obtain own_usd. Add the five joint buckets separately to reconstruct joint_whole_usd. '
        'Reported amounts also include other, party, unallocated and payer-only amounts where applicable. '
        'Compare each component in RECOUNT.tsv with DATA.tsv. The difference is the recalculated amount less the supplied amount.',
        '4. Read the public_url and public_locator in CITATIONS.tsv together. The saved_locator and saved_sha256 refer to the stored input identified in SOURCES.tsv. '
        'A saved search result or index may contain a filing. Its hash covers the stored object only. '
        'Where the source has no public link, follow the citation to the underlying record. QUALIFICATIONS.tsv gives the dated limits.',
        *(['5. ADS.tsv identifies the ad measures and their own source rows. Use RECORDS.tsv and CITATIONS.tsv for each referenced line. '
           'Keep advertising outside the gift calculation.'] if data['ads'] else []), '',
        '## Reproduce the image', '',
        'INPUT.json holds this member’s evidence and drawing choices. CARD.json has the display strings. ARTWORK.json identifies each rendered text box. '
        'Run from this directory with Python, Pillow with RAQM and the enclosed Newsreader and Inter fonts. Choose an unused output directory. '
        'The command checks the tables, repeats the signed calculation and compares the image bytes before writing CARD.png and RECOUNT.tsv.', '',
        '~~~sh','python3 -IB redraw.py --out NEW_DIRECTORY','~~~',''])


def draw(data,fonts):
    spec=display(data)
    value,_,_=lead(data)
    if spec['amount']!=usd(value):
        raise ValueError('unsupported leading figure')
    im,boxes=art.render(spec,fonts)
    try:
        if im.width!=3000 or im.height>3750:
            raise ValueError('card dimensions')
        stream=BytesIO()
        im.save(stream,format='PNG')
        return stream.getvalue(),spec,boxes
    finally:
        im.close()

def ad_type(ad):
    kind=ad['kind']
    if kind=='video':
        if ad['amount_usd'] or not ad['speech_ask']:
            raise ValueError('a separate video requires its observed words and carries no price')
        return kind
    if CENT(ad['amount_usd'])<=0:
        raise ValueError('missing positive dollar figure')
    if ad['source_type']=='PF1' and kind in ('invoice','order'):
        return kind
    if ad['source_type']=='FEC' and kind=='support' and ad['position']=='support':
        return 'for'
    raise ValueError('unknown ad measure')


def check_ads(data):
    records={r['record_id']:r for r in data['records']}
    kinds=set()
    for ad in data['ads']:
        kind=ad_type(ad)
        if kind in kinds:
            raise ValueError('repeated measure')
        kinds.add(kind)
        if not when(ad['start']) or not when(ad['end_date']) or not when(ad['cutoff']) or not ad['start']<=ad['end_date']<=ad['cutoff']:
            raise ValueError('ad dates')
        if kind=='video':
            continue
        name,count={'for':('fec_support',3),'invoice':('invoice',11),'order':('order_gross',10)}[kind]
        selected=[records[i] for i in ad['source_rows'].split(',') if records[i]['component']==name]
        if len(selected)!=count or sum(CENT(r['usd']) for r in selected)!=CENT(ad['amount_usd']):
            raise ValueError('ad amount does not reconcile to the individual supporting lines')
    if kinds and kinds not in ({'invoice','order','video'},{'for'}):
        raise ValueError('incomplete or unapproved ad set')


def ad_description(ad):
    mode=ad_type(ad)
    basis={'invoice':'Gross invoiced by stations','order':'Orders for the same buys, excluded',
           'video':'Separate video, first observed','for':'Independent expenditures in support, dissemination date'}[mode]
    dates=when(ad['start'])
    if ad['start']!=ad['end_date']:
        dates+=' through '+when(ad['end_date'])
    if mode in ('invoice','order'):
        dates='Flight dates '+dates
    figure=usd(CENT(ad['amount_usd']))+' · ' if ad['amount_usd'] else ''
    return (f"{basis} · {ad['spender']} · {figure}{dates}. Records through {when(ad['cutoff'])}. "
            f"{ad['basis'].rstrip('.')}. {ad['label'].rstrip('.')}. {ad['speech_ask']}").strip()


def display(data):
    check_ads(data)
    amount,mode,_=lead(data)
    design=data['layout']
    m=data['member']
    if mode!=design['lead']:
        raise ValueError('wrong headline measure')
    gifts=categories(data)
    rows=[]
    for row in design['rows']:
        value=''
        if row['field']:
            category,key=row['field'].split('.')
            value=formatted(gifts[category],key)
        rows.append(dict(label=row['label'],value=value))
    extra={'funding':design['funding']} if design.get('funding') else {}
    if design.get('source_strong'):
        extra['source_strong']=design['source_strong']
    return dict(name=m['name'],amount=usd(amount),rows=rows,**extra,
                **select(design,('kicker','subtitle','label','source','note')))
