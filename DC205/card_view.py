"""Public tables, amounts and redraw for one member's reported gifts."""
import csv
import io
from io import BytesIO

import art
import evidence as record
import gift_display
import reconcile

GIFT_COLUMNS = ('category since cutoff reporting_side reported_usd direct_campaign_usd direct_leadership_usd '
                'joint_whole_usd joint_campaign_usd joint_leadership_usd joint_party_usd joint_other_usd '
                'joint_pending_usd additional_campaign_share_usd additional_leadership_share_usd payer_only_usd '
                'own_campaign_usd own_leadership_usd own_usd recipient_ids joint_ids other_ids source_rows').split()
AD_COLUMNS = ('source_type spender spender_id kind basis amount_usd start end_date cutoff position label '
              'speech_ask source_rows').split()
RECORD_COLUMNS = ('record_id category component usd date committee_id committee source_key source_line '
                  'filing transaction original_line link').split()
SOURCE_COLUMNS = ('source_key sha256 public_url').split()
DETAIL_COLUMNS = {'accounting':reconcile.ACCOUNTING_COLUMNS, 'citations':reconcile.CITATION_COLUMNS,
                  'qualifications':reconcile.QUALIFICATION_COLUMNS}
RECOUNT_COLUMNS = reconcile.RECOUNT_COLUMNS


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


OTHER_COLUMNS = 'date employer_as_listed committee_id committee usd filing original_line transaction link'.split()


def split(data):
    """The gifts from people at other AI companies stand apart: their own table, their own row, in no sum."""
    return {k:v for k,v in data.items() if k!='other_ai'}, data['other_ai']


def other_note(rows):
    total=sum(gift_display.cents(r['usd']) for r in rows)
    return ('\n### People at other AI companies\n\n- Individual gifts listing OpenAI, Google DeepMind or Trajectory Labs as employer, from Jan. 1, 2025, in the same reports: '
            + gift_display.usd(total)+', all to the campaign committee. Trajectory Labs tests AI models. These gifts are in no other sum on the card. [Every one of them](OTHER_AI.tsv).\n')


def documents(data,spec):
    view,other=split(data)
    extra=[r for r in spec['rows'] if r['label'].startswith('Separate · People at')]
    docs=base_documents(view,{**spec,'rows':[r for r in spec['rows'] if r not in extra]})
    flat=extra[0]['label'].replace('\n',' ')
    for name,old,new in (('CAPTION_FACTS.txt','Separate · Anthropic lobbyists’',flat+' · '+extra[0]['value']+'\n'),
                         ('README.md','| Separate · Anthropic lobbyists’','| '+flat+' | '+extra[0]['value']+' |\n')):
        text=docs[name].decode()
        if text.count(old)!=1:
            raise ValueError('no place for the row of the other companies in '+name)
        docs[name]=text.replace(old,new+old).encode()
    docs['OTHER_AI.tsv']=table(other,OTHER_COLUMNS)
    text=docs['README.md'].decode()
    first='\n\nAll of it came in since August 2, 2026. The reports run'
    if text.count(first+' through Nov. 23, 2026. All gifts')!=1:
        raise ValueError('no place for the days under the table')
    docs['README.md']=text.replace(first+' through Nov. 23, 2026. All gifts','\n\nAll of the $38,500 came in since August 2, 2026. The lobbyists\u2019 gifts are from February and March 2026. The reports run through Nov. 23, 2026. All gifts').encode()
    docs['README.md']=docs['README.md'].rstrip(b'\n')+b'\n'+other_note(other).encode()
    return docs


def base_documents(view,spec):
    return {**evidence(view),
            'CAPTION_FACTS.txt':record.facts(view,spec).encode(),
            'README.md':record.readme(view,spec).encode()}


def display(data):
    view,other=split(data)
    reconcile.recount(view)
    spec=gift_display.display(view)
    if {r['committee_id'] for r in other}!={'C00581074'} or not all(any(w in r['employer_as_listed'].lower() for w in ('openai','deepmind','trajectory')) for r in other):
        raise ValueError('other AI companies')
    row=dict(label='Separate · People at OpenAI, Google DeepMind and\nTrajectory Labs, gifts to the campaign', value=gift_display.usd(sum(gift_display.cents(r['usd']) for r in other)))
    spec['rows'].insert(2,row)
    if len(spec['rows'])>gift_display.MAX_ROWS:
        raise ValueError('too many rows')
    return spec


def draw(data,fonts):
    spec=display(data)
    im,boxes=art.render(spec,fonts)
    try:
        if im.width!=3000 or im.height>3750:
            raise ValueError('card dimensions')
        stream=BytesIO()
        im.save(stream,format='PNG')
        return stream.getvalue(),spec,boxes
    finally:
        im.close()

