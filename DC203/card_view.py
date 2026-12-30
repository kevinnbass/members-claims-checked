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


def documents(view,spec):
    return {**evidence(view),
            'CAPTION_FACTS.txt':record.facts(view,spec).encode(),
            'README.md':record.readme(view,spec).encode()}


def display(data):
    reconcile.recount(data)
    return gift_display.display(data)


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

