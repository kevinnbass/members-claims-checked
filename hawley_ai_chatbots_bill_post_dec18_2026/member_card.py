#!/usr/bin/env python3
"""member_card.py: a donations card on demand for any sitting member of Congress.

One squarish card in the look of the Frontier Ledger's analysis figures: what one
member took from Anthropic's side and from Nvidia's side (people who name the company as employer, the company's PAC,
lobbyists on the company's reports), with the ads FOR and AGAINST the member beside it (never added to the gifts, never
netted) and Public First Action's own issue advertising as a third line. Every number on the card is a cell of a FROZEN
copy of the Times-check project's tables (read only).

The script names no path of the machine it runs on. Where the fonts, the tables' project, the posts table and the shape
checker are on a machine is read from member_card_local.json beside this script, when that file is there; without it
they are given on the command line (--fonts, --source, --posts), so the copy of this script in a repository entry is
this same file.

Commands (python3 -I member_card.py COMMAND ...):
  freeze [--source DIR] [--snapshots DIR]            copy the tables into snapshots/<UTC>/ with SHA256SUMS; replaces nothing
  list [--top N] [--snapshot DIR]                    rank, name, party-state, both sides' totals and ads
  make --member WHO --out DIR [--snapshot DIR] [--posts FILE] [--fonts DIR] [--lead KIND] [--panel on|off]
                                                     WHO: a full name, a unique last name, a member_key or a bioguide id
                                                     The card leads with the largest single kind of money on the member:
                                                     gifts from Anthropic's side, ads for, ads against (the four
                                                     committees, FEC), or TV time billed by invoice for issue ads under
                                                     the member's name; a tie goes to gifts. --lead gifts|ads_for|
                                                     ads_against|tv_billed forces one (default auto).
  make --politician WHO --out DIR ...                a candidate who is not a sitting member (spending_politicians.tsv)
  redraw ENTRY_DIR [--out DIR] [--fonts DIR]         the card again from a REPO_ENTRY folder alone; exit 1 if CARD.json differs
  check DIR [--fonts DIR]                            the placement checks on a made card, each with its verdict
  sheet --top N --out DIR [--snapshot DIR]           a contact sheet of the first N members' cards
  specs [--snapshot DIR]                             compute all 533 specs (not drawn) and print the roster checks
Exit codes: 0 done; 1 a check failed or CARD.json differs; 2 a refusal (unknown or ambiguous WHO, bad arguments,
a snapshot whose sums do not hold, a card too tall). Standard library and PIL only; no network.
"""
import csv, datetime, difflib, hashlib, json, os, re, shutil, sys, unicodedata
from decimal import Decimal as D, ROUND_HALF_UP
from pathlib import Path

# ---------------------------------------------------------------------------------------------------------------------
# THE LOOK: colours and type in ONE table (LOOK.md sections 2 to 4; section 7: the cards' colours, Newsreader ~650).
# Two companies side by side: the accent stands for Anthropic's side, slate (the secondary ink) for Nvidia's (LOOK.md,
# the supervisor's ruling of Dec. 18, R-337); the accent then marks nothing else on the card.
STYLE = {
    'W': 3000, 'MAX_RATIO': 1.25, 'MIN_H': 3000, 'MARGIN': 135,
    'paper': '#faf9f5', 'ink': '#141413', 'ink2': '#4a4843', 'muted': '#77736a', 'line': '#e1dcd0', 'soft': '#eeebe2',
    'accent': '#c96442', 'accent_text': '#9a3e20', 'slate': '#3b4a5e',
    # kinds inside a side's bar: the side's colour, then two tints of it (same hue, no new colour)
    'a_kinds': ['#c96442', '#dc9a80', '#ecc9b9'], 'n_kinds': ['#3b4a5e', '#7d8899', '#bcc3cd'],
    'ad_kinds': ['#4a4843'],   # the bar of ad spending on an ads-lead card: the secondary ink, no new colour
    'serif': 'newsreader.woff2', 'sans': 'inter.woff2', 'serif_wght': 650,
    'kicker': 72, 'headline': 200, 'headline_min': 140, 'sub': 84, 'number': 380, 'label': 108, 'body': 80, 'small': 72,
    'hair': 4, 'accent_bar': 22, 'bar_h': 96, 'min_text_px': 70, 'pad': 46, 'gap': 90,
}
# a card whose material is longer is drawn in the compact sizes before it is refused (never stretched)
COMPACT = {'headline': 176, 'number': 300, 'label': 96, 'body': 74, 'small': 70, 'sub': 76, 'bar_h': 84, 'pad': 30, 'gap': 56}
TIGHT = {'headline': 160, 'number': 250, 'label': 88, 'body': 72, 'small': 70, 'sub': 72, 'bar_h': 74, 'pad': 22, 'gap': 40}
PRESETS = ({}, COMPACT, TIGHT)
HERE = Path(__file__).resolve().parent


def _local():
    """This machine's own places, from member_card_local.json beside the script: fonts, source, posts, shape_check,
    live_roots. No file: none is set."""
    try:
        return json.loads((HERE / 'member_card_local.json').read_text(encoding='utf-8'))
    except FileNotFoundError:
        return {}


LOCAL = _local()
FONTS_DEFAULT = Path(LOCAL['fonts']) if LOCAL.get('fonts') else None
SOURCE_DEFAULT = Path(LOCAL['source']) if LOCAL.get('source') else None
POSTS_DEFAULT = Path(LOCAL['posts']) if LOCAL.get('posts') else None
SHAPE_CHECK = Path(LOCAL['shape_check']) if LOCAL.get('shape_check') else None
SNAPSHOTS_DEFAULT = HERE / 'snapshots'
# the files a snapshot holds (relative to the source project); the card reads no other
FROZEN = ['tables/member_money_both_sides.tsv', 'tables/member_money_summary.txt', 'tables/spending_politicians.tsv',
          'tables/spending_issue_ads.tsv', 'tables/station_documents.tsv', 'tables/spending_committees.tsv',
          'tables/committee_ads_by_candidate.tsv', 'tables/politician_money_all.tsv', 'tables/card_spending_texts.tsv',
          'README.md', 'scripts/member_join.py']
LIVE_ROOTS = [Path(x) for x in LOCAL.get('live_roots', [])]   # the tables' own project: a card is never written into it
WORDS_FORBIDDEN = ['anthropic gave', 'nvidia gave', 'donated by anthropic', 'donated by nvidia', 'steered', 'steer ',
                   'coordinated', 'directed', ' he ', ' she ', ' his ', ' her ', ' him ']
# the sentence of Anthropic's statement, as the tables' owner words it (card_spending_texts.tsv quoted_sub / com_sub)
STATEMENT = ('Anthropic announced $40 million to Public First Action, which names no donors, and says that money cannot be '
             'used to influence the election of any candidate.')


class Refusal(Exception):
    pass


# ---------------------------------------------------------------------------------------------------------------------
# helpers
def sha(b):
    return hashlib.sha256(b).hexdigest()


def utcnow():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')


def read_tsv_text(text):
    rows = list(csv.DictReader(text.splitlines(), delimiter='\t'))
    return rows


def usd(x):
    return '$' + f'{D(x).quantize(D(1), rounding=ROUND_HALF_UP):,}'


def norm(s):
    s = unicodedata.normalize('NFKD', s)
    s = ''.join(c for c in s if not unicodedata.combining(c))
    return re.sub(r'[^a-z0-9 ]+', ' ', s.lower().replace('-', ' ')).split()


def ordinal(n):
    suf = 'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')
    return f'{n}{suf}'


STATES = {'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California', 'CO': 'Colorado',
          'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia', 'HI': 'Hawaii', 'ID': 'Idaho',
          'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa', 'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana',
          'ME': 'Maine', 'MD': 'Maryland', 'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota',
          'MS': 'Mississippi', 'MO': 'Missouri', 'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada',
          'NH': 'New Hampshire', 'NJ': 'New Jersey', 'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina',
          'ND': 'North Dakota', 'OH': 'Ohio', 'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania',
          'RI': 'Rhode Island', 'SC': 'South Carolina', 'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas',
          'UT': 'Utah', 'VT': 'Vermont', 'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia',
          'WI': 'Wisconsin', 'WY': 'Wyoming', 'AS': 'American Samoa', 'DC': 'District of Columbia', 'GU': 'Guam',
          'MP': 'Northern Mariana Islands', 'PR': 'Puerto Rico', 'VI': 'U.S. Virgin Islands'}
MONTHS = ['Jan.', 'Feb.', 'March', 'April', 'May', 'June', 'July', 'Aug.', 'Sept.', 'Oct.', 'Nov.', 'Dec.']


def ap_date(iso):
    y, m, d = (int(x) for x in iso.split('-'))
    return f'{MONTHS[m - 1]} {d}, {y}'


def flight_text(s):
    m = re.match(r'(\d{4})-(\d\d)-(\d\d) to (\d{4})-(\d\d)-(\d\d)', s or '')
    if not m:
        return None
    y1, m1, d1, y2, m2, d2 = (int(x) for x in m.groups())
    if y1 == y2 and m1 == m2:
        return f'{MONTHS[m1 - 1]} {d1} to {d2}, {y1}'
    if y1 == y2:
        return f'{MONTHS[m1 - 1]} {d1} to {MONTHS[m2 - 1]} {d2}, {y1}'
    return f'{ap_date(m.group(0)[:10])} to {ap_date(m.group(0)[-10:])}'


# ---------------------------------------------------------------------------------------------------------------------
# the source set: a snapshot folder (freeze) or a repository entry's rows (redraw); both hold the same file names
class Source:
    def __init__(self, root, label):
        self.root = Path(root)
        self.label = label
        sums = self.root / 'SHA256SUMS'
        if not sums.is_file():
            raise Refusal(f'no SHA256SUMS in {self.root}')
        self.sums = {}
        for line in sums.read_text(encoding='utf-8').splitlines():
            if line.strip():
                h, name = line.split(None, 1)
                self.sums[name.strip().lstrip('*')] = h
        self.cache = {}
        self.bad = []
        for name, h in self.sums.items():
            p = self.root / name
            if not p.is_file():
                self.bad.append(f'{name}: missing')
            elif sha(p.read_bytes()) != h:
                self.bad.append(f'{name}: sha256 differs from SHA256SUMS')
        if self.bad:
            raise Refusal(f'the {label} {self.root} does not hold its sums: ' + '; '.join(self.bad))
        self.sums_sha = sha(sums.read_bytes())

    def has(self, name):
        return name in self.sums

    def text(self, name):
        if name not in self.sums:
            raise Refusal(f'{name} is not in the {self.label} {self.root}')
        if name not in self.cache:
            b = (self.root / name).read_bytes()
            if sha(b) != self.sums[name]:
                raise Refusal(f'{name} changed after its check')
            self.cache[name] = b.decode('utf-8')
        return self.cache[name]

    def rows(self, name):
        return read_tsv_text(self.text(name))


def newest_snapshot(root=SNAPSHOTS_DEFAULT):
    root = Path(root)
    c = sorted(p for p in root.iterdir() if p.is_dir() and (p / 'SHA256SUMS').is_file()) if root.is_dir() else []
    if not c:
        raise Refusal(f'no snapshot under {root}: run freeze first')
    return c[-1]


def freeze(source=SOURCE_DEFAULT, snapshots=SNAPSHOTS_DEFAULT):
    if not source:
        raise Refusal('freeze needs --source DIR (the folder that holds tables/): no member_card_local.json names one')
    source, snapshots = Path(source), Path(snapshots)
    stamp = utcnow()
    out = snapshots / stamp
    if out.exists():
        raise Refusal(f'{out} exists; a second freeze makes a new folder and replaces nothing')
    out.mkdir(parents=True)
    lines, meta = [], {'frozen_utc': stamp, 'source': str(source), 'files': {}}
    for rel in FROZEN:
        b = (source / rel).read_bytes()          # read once; the copy is these bytes
        st = (source / rel).stat()
        (out / rel).parent.mkdir(parents=True, exist_ok=True)
        (out / rel).write_bytes(b)
        if sha((out / rel).read_bytes()) != sha(b):
            raise Refusal(f'copy of {rel} does not read back')
        lines.append(f'{sha(b)}  {rel}')
        meta['files'][rel] = {'sha256': sha(b), 'bytes': len(b),
                              'source_mtime_utc': datetime.datetime.fromtimestamp(st.st_mtime, datetime.timezone.utc).isoformat()}
    (out / 'SHA256SUMS').write_text('\n'.join(lines) + '\n', encoding='utf-8')
    (out / 'FROZEN.json').write_text(json.dumps(meta, indent=1) + '\n', encoding='utf-8')
    for p in sorted(out.rglob('*')):
        if p.is_file():
            p.chmod(0o444)
    return out


# ---------------------------------------------------------------------------------------------------------------------
# coverage: read from the project's own words, never typed
def coverage(src):
    """Return dict with since, filings_to, roster, ledger, ads_kind; each with (file, line_no, line)."""
    out = {}
    mj = src.text('scripts/member_join.py').splitlines()
    for i, l in enumerate(mj, 1):
        m = re.search(r'on record since (\d{4}-\d\d-\d\d)', l)
        if m and 'since' not in out:
            out['since'] = (m.group(1), 'scripts/member_join.py', i, l)
        m = re.search(r'roster of (\d{4}-\d\d-\d\d)', l)
        if m and 'roster' not in out:
            out['roster'] = (m.group(1), 'scripts/member_join.py', i, l)
        m = re.search(r'ads\s+Frontier Ledger (\w+): ads naming the member by committees Public First Action paid', l)
        if m and 'ledger' not in out:
            out['ledger'] = (m.group(1), 'scripts/member_join.py', i, l)
    rd = src.text('README.md').splitlines()
    for i, l in enumerate(rd, 1):
        m = re.search(r'filings after ([A-Z][a-z]+\.? \d{1,2}, \d{4})', l)
        if m and 'filings_to' not in out:
            out['filings_to'] = (m.group(1), 'README.md', i, l)
    for k in ('since', 'roster', 'ledger', 'filings_to'):
        if k not in out:
            raise Refusal(f'coverage "{k}" not found in the source project\'s own words; the card is not drawn')
    return out


# ---------------------------------------------------------------------------------------------------------------------
# finding WHO
def resolve(rows, who, key='member_key', bio='bioguide'):
    w = who.strip()
    for r in rows:
        if r.get(key) and (r[key] == w or (bio and r.get(bio, '').upper() == w.upper())):
            return r
    nw = norm(w)
    if not nw:
        raise Refusal('empty WHO')
    exact = [r for r in rows if norm(r['name']) == nw]
    if len(exact) == 1:
        return exact[0]
    cands = [r for r in rows if all(t in norm(r['name']) for t in nw)]
    if len(cands) == 1:
        return cands[0]
    if len(cands) > 1:
        raise Refusal(f'"{who}" is ambiguous; candidates: ' + '; '.join(
            f"{r['name']} ({r.get(key) or ''}{', ' + r[bio] if bio and r.get(bio) else ''})" for r in cands))
    names = [r['name'] for r in rows]
    near = difflib.get_close_matches(w, names, n=5, cutoff=0.5)
    raise Refusal(f'"{who}" is unknown' + (('; nearest: ' + '; '.join(near)) if near else '; no near name'))


# ---------------------------------------------------------------------------------------------------------------------
# the spec: every text and number as drawn
class Nums:
    def __init__(self, src_sha):
        self.rows = []
        self.src_sha = src_sha

    def add(self, nid, what, value, table, key_col, key, column, display, method='cell'):
        self.rows.append({'id': nid, 'what': what, 'value': str(value), 'display': display, 'table': table,
                          'row_key_column': key_col, 'row_key': key, 'column': column, 'method': method,
                          'sources_sha256': self.src_sha})
        return display


def side_rank(members, col, key):
    """Competition rank by col descending; returns (rank, ties[list of names], n_with_value, n_zero)."""
    me = next(r for r in members if r['member_key'] == key)
    v = D(me[col])
    above = sum(1 for r in members if D(r[col]) > v)
    ties = [r['name'] for r in members if D(r[col]) == v and r['member_key'] != key]
    return above + 1, ties, sum(1 for r in members if D(r[col]) > 0), sum(1 for r in members if D(r[col]) == 0)


def role_line(chamber, party, state):
    st = STATES.get(state, state)
    if chamber == 'Senate':
        return f'U.S. senator, {party}-{state}', st
    return f'U.S. representative, {party}-{state}', st


LEADS = ('gifts', 'ads_for', 'ads_against', 'tv_billed')


def member_spec(src, who=None, member=None, lead='auto', panel_on=True):
    members = src.rows('tables/member_money_both_sides.tsv')
    if len(members) != 533:
        raise Refusal(f'the members table holds {len(members)} rows, not 533')
    m = member or resolve(members, who)
    key, name = m['member_key'], m['name']
    T = 'tables/member_money_both_sides.tsv'
    N = Nums(src.sums_sha)
    cov = coverage(src)
    # ---- numbers from the member's row
    a = {c: D(m[c]) for c in ('a_employees', 'a_pac', 'a_lobbyists', 'a_direct')}
    n = {c: D(m[c]) for c in ('n_employees', 'n_pac', 'n_lobbyists', 'n_direct')}
    disp = {}
    for c, what in [('a_employees', 'gifts from people who name Anthropic as employer'), ('a_pac', "gifts from Anthropic's PAC"),
                    ('a_lobbyists', "gifts from lobbyists on Anthropic's reports"), ('a_direct', "Anthropic's side, the three kinds together"),
                    ('n_employees', 'gifts from people who name Nvidia as employer'), ('n_pac', "gifts from Nvidia's PAC"),
                    ('n_lobbyists', "gifts from lobbyists on Nvidia's reports"), ('n_direct', "Nvidia's side, the three kinds together")]:
        disp[c] = N.add(c, what, m[c], T, 'member_key', key, c, usd(m[c]))
    rank, ties, n_pos, n_zero = side_rank(members, 'a_direct', key)
    disp['rank'] = N.add('rank', "rank by Anthropic's side among the 533 (1 = most; ties share a rank)", rank, T, 'member_key',
                         key, 'a_direct', ordinal(rank), method='computed: 1 + members with a larger a_direct, over all 533 rows')
    disp['n_members'] = N.add('n_members', 'members of Congress in the table', len(members), T, '*', '*', '*', str(len(members)),
                              method='computed: row count')
    if a['a_direct'] == 0:
        disp['n_zero'] = N.add('n_zero', "members with nothing from Anthropic's side", n_zero, T, '*', '*', 'a_direct',
                               f'{n_zero:,}', method='computed: rows with a_direct = 0')
    # ---- ads (ruling 2): only committees with half or more of their money from Public First Action, as the
    # project's spending_politicians.tsv counts them (ads_for_counted_usd, ads_against_counted_usd)
    ads_for, ads_against, rule_committees = counted_ads(src, key)
    has_ads = ads_for > 0 or ads_against > 0
    if has_ads:
        TP = 'tables/spending_politicians.tsv'
        # round 3 (b): a side that is zero prints no line, so it is no number of the card
        if ads_for > 0:
            disp['ads_for'] = N.add('ads_for', f'ads for {name} by committees with half or more of their money from Public First Action',
                                    ads_for, TP, 'member_key', key, 'ads_for_counted_usd', usd(ads_for))
        if ads_against > 0:
            disp['ads_against'] = N.add('ads_against', f'ads against {name} by committees with half or more of their money from '
                                        'Public First Action', ads_against, TP, 'member_key', key, 'ads_against_counted_usd',
                                        usd(ads_against))
        TC = 'tables/spending_committees.tsv'
        nr = len(rule_committees)
        disp['n_rule'] = N.add('n_rule', 'committees with half or more of their money from Public First Action (share_public_first_action_pct >= 50)',
                               nr, TC, '*', '*', 'share_public_first_action_pct', NUMWORDS.get(nr, str(nr)),
                               method='computed: rows with share_public_first_action_pct >= 50')
        for c in rule_committees:
            N.add('rule_committee', 'a committee the rule keeps: ' + c['committee'], c['share_public_first_action_pct'], TC,
                  'committee_id', c['committee_id'], 'share_public_first_action_pct', c['committee'], method='cell')
    # ---- issue advertising (station files, Google's list) for this member, if the table has a row
    iss = next((r for r in src.rows('tables/spending_issue_ads.tsv') if r['member_key'] == key), None)
    issue = None
    if iss and (D(iss['tv_total_usd']) > 0 or D(iss['google_high_usd']) > 0):
        TI = 'tables/spending_issue_ads.tsv'
        docs = [r for r in src.rows('tables/station_documents.tsv') if r['member_key'] == key]
        advertisers = sorted({r['advertiser_as_filed'] for r in docs})
        if not docs or not all('public first' in x.lower() for x in advertisers):
            raise Refusal(f'issue advertising for {name}: the station documents do not all name Public First Action as advertiser: {advertisers}')
        issue = {}
        for c, what in [('tv_invoiced_usd', 'TV time invoiced by stations'), ('tv_ordered_no_invoice_usd', 'TV time ordered, no invoice on file'),
                        ('google_low_usd', "Google's political-ads list, low end"), ('google_high_usd', "Google's political-ads list, high end")]:
            issue[c] = D(iss[c])
            disp[c] = N.add(c, f'issue ads for {name} paid for by Public First Action: {what}', iss[c], TI, 'member_key', key, c, usd(iss[c]))
        N.add('station_docs', 'station documents naming Public First Action as advertiser', len(docs), 'tables/station_documents.tsv',
              'member_key', key, 'advertiser_as_filed', str(len(docs)), method='computed: rows of this member')
        issue['flight'] = flight_text(iss['flight'])
        issue['label'] = iss['station_label'].split(' (')[0]
        if issue['flight']:
            N.add('flight', 'dates of the TV time', iss['flight'], TI, 'member_key', key, 'flight', issue['flight'], method='cell-text')
        N.add('station_label', "the stations' label", iss['station_label'], TI, 'member_key', key, 'station_label', issue['label'],
              method='cell-text')
    # ---- coverage numbers that print
    add_common(N, src, cov)
    since_disp = ap_date(cov['since'][0])
    N.add('since', 'gifts counted from this date', cov['since'][0], cov['since'][1], 'line', cov['since'][2], 'text', since_disp,
          method='read: ' + cov['since'][3].strip())
    N.add('filings_to', 'filings received to this date', cov['filings_to'][0], cov['filings_to'][1], 'line', cov['filings_to'][2],
          'text', cov['filings_to'][0], method='read: ' + cov['filings_to'][3].strip())
    # ---- texts
    role, state_name = role_line(m['chamber'], m['party'], m['state'])
    texts = {}
    # round 3 (a): the kicker says ADS only when an ads row is drawn (the committees' ads or the issue ads)
    ads_drawn = has_ads or bool(issue)
    texts['kicker'] = 'ANTHROPIC, NVIDIA & CONGRESS · ' + ('GIFTS AND ADS' if ads_drawn else 'GIFTS')
    texts['headline'] = name
    texts['sub'] = f'{role} ({state_name})'
    texts['number'] = disp['a_direct']
    texts['number_label'] = [('from ', 0), ("Anthropic's side", 1)]
    if a['a_direct'] > 0:
        # ruling 1: ties share the better rank; the other member named only when exactly two are tied
        nt = ''
        if len(ties) > 1:
            nt = N.add("n_ties", "other members tied at this rank", len(ties), T, "*", "*", "a_direct", str(len(ties)),
                       method="computed: other rows with the same a_direct")
        if rank == 1:
            tie = f', tied with {ties[0]}' if len(ties) == 1 else (f', tied with {nt} others' if ties else '')
            texts['number_note'] = (f'Gifts since {since_disp}: the most of any of the {disp["n_members"]} members of Congress'
                                    f'{tie}.')
        elif len(ties) == 1:
            texts['number_note'] = (f'Gifts since {since_disp}: tied for {disp["rank"]} of the {disp["n_members"]} members of Congress '
                                    f'with {ties[0]}.')
        elif ties:
            texts['number_note'] = (f'Gifts since {since_disp}: tied for {disp["rank"]} of the {disp["n_members"]} members of Congress, '
                                    f'tied with {nt} others.')
        else:
            texts['number_note'] = (f'Gifts since {since_disp}: the {disp["rank"]} most of the {disp["n_members"]} members of Congress.')
    else:
        texts['number_note'] = (f'No gift from Anthropic\'s side since {since_disp}, as for {disp["n_zero"]} of the '
                                f'{disp["n_members"]} members of Congress.')
    rows = []
    any_a, any_n = a['a_direct'] > 0, n['n_direct'] > 0
    if any_a:
        rows.append({'bullet': 'accent', 'text': [
            (f'{disp["a_employees"]}', 'b'), (' from people who name Anthropic as employer, ', ''),
            (f'{disp["a_pac"]}', 'b'), (" from Anthropic's PAC, ", ''), (f'{disp["a_lobbyists"]}', 'b'),
            (" from lobbyists on Anthropic's reports.", '')]})
    if any_n:
        rows.append({'bullet': 'slate', 'text': [
            ("Nvidia's side: ", ''), (disp['n_employees'], 'b'),
            (' from people who name Nvidia as employer, ', ''), (disp['n_pac'], 'b'), (" from Nvidia's PAC, ", ''),
            (disp['n_lobbyists'], 'b'), (" from lobbyists on Nvidia's reports.", '')]})
    else:
        rows.append({'bullet': 'slate', 'text': [("Nvidia's side: ", ''), (disp['n_direct'], 'b'), (' of the three kinds.', '')]})
    ads_row_note = STATEMENT if (has_ads or issue) else None
    if has_ads:   # ruling 6: no ads row at all when both are zero under ruling 2's rule; round 3 (b): no line of zeros
        by = (f', reported to the FEC by the {disp["n_rule"]} committees that got half or more of their money from '
              'Public First Action.')
        if ads_for > 0:
            rows.append({'bullet': 'ink', 'kind': 'ads_for', 'text': [(disp['ads_for'], 'b'), (f' of ads for {name}' + by, '')]})
        if ads_against > 0:
            rows.append({'bullet': 'ink', 'kind': 'ads_against', 'text': [
                (disp['ads_against'], 'b'),
                (f' of ads against {name}' + (', by the same committees.' if ads_for > 0 else by), '')]})
    if issue:
        parts = [('Issue ads paid for by Public First Action', ''),
                 (f', which stations labelled “{issue["label"]}”' if issue['label'] else '', ''),
                 (f', {issue["flight"]}' if issue['flight'] else '', ''), (': ', ''),
                 (disp['tv_invoiced_usd'], 'b'), (' of TV time invoiced by stations', '')]
        if issue['tv_ordered_no_invoice_usd'] > 0:
            parts += [(', ', ''), (disp['tv_ordered_no_invoice_usd'], 'b'), (' more ordered with no invoice on file', '')]
        if issue['google_high_usd'] > 0:
            parts += [("; Google's political-ads list, ", ''), (disp['google_low_usd'], 'b'), (' to ', ''),
                      (disp['google_high_usd'], 'b')]
        parts += [('.', '')]
        rows.append({'bullet': 'ink', 'kind': 'issue_ads', 'text': parts})
    if ads_row_note:
        rows[-1]['note'] = ads_row_note
    panel = None
    if any_a or any_n:
        panel = {'title': 'Gifts from each side, on one scale', 'scale_max': str(max(a['a_direct'], n['n_direct'])),
                 'bars': [{'side': 'Anthropic', 'label': "Anthropic's side", 'total': disp['a_direct'], 'colour': 'a_kinds',
                           'kinds': [['employees', str(a['a_employees'])], ['pac', str(a['a_pac'])], ['lobbyists', str(a['a_lobbyists'])]]},
                          {'side': 'Nvidia', 'label': "Nvidia's side", 'total': disp['n_direct'], 'colour': 'n_kinds',
                           'kinds': [['employees', str(n['n_employees'])], ['pac', str(n['n_pac'])], ['lobbyists', str(n['n_lobbyists'])]]}],
                 'key': ['employees', "the company's PAC", "lobbyists on the company's reports"]}
    foot_bold = "A person's gift is that person's own money." + (
        ' An ad is the spending of the group that bought it.' if ads_drawn else '')
    foot = (f'Sources: FEC filings received to {cov["filings_to"][0]}; gifts since {since_disp}. Employees: people who name '
            'the company as their employer.')
    if has_ads:
        foot += (f' Ads: independent expenditures (ads, mail, texts, canvassing), Frontier Ledger release {cov["ledger"][0]}.')
    if issue:
        foot += ' Issue ads: stations\u2019 political files at the FCC and Google\u2019s political-ads list.'
    if not any_a and not any_n and not has_ads and not issue:
        texts['plain'] = 'Nothing from either side on these records.'
    # ---- round 5 (desk request R-355; the supervisor's rulings, message 292ab8): the card leads with the largest SINGLE
    # kind of money on the member, each as the record prints it: (a) gifts from Anthropic's side; (b) ads for the member
    # and (c) ads against the member by the four committees (FEC); (d) TV time billed by invoice for issue ads under the
    # member's name. Orders without an invoice never lead and never add into a lead; kinds are not summed; a tie goes
    # to gifts. Where gifts lead the card is as it was.
    cands = [('gifts', a['a_direct'])]
    if ads_for > 0:
        cands.append(('ads_for', ads_for))
    if ads_against > 0:
        cands.append(('ads_against', ads_against))
    if issue and issue['tv_invoiced_usd'] > 0:
        cands.append(('tv_billed', issue['tv_invoiced_usd']))
    if lead == 'auto':
        lead = max(cands, key=lambda c: c[1])[0]      # max keeps the first of equal sums: gifts
    elif lead not in dict(cands):
        raise Refusal(f'--lead {lead}: {name} has no money of that kind (here: {", ".join(k for k, _ in cands)})')
    if lead != 'gifts':
        senate = m['chamber'] == 'Senate'
        announced = N.add('announced_usd', "Anthropic's announced sum to Public First Action, written out", '40000000',
                          'tables/card_spending_texts.tsv', 'key', 'com_sub', 'text', usd('40000000'),
                          method='read: the sum of the owner\'s sentence ("$40 million"), written out')
        paid = f'Anthropic announced {announced} for the group.'
        texts['rank_note'] = texts['number_note']   # the rank by gifts is not drawn beside a big number of ads
        texts['number_bar'] = 'ink'
        lead_row = {'tv_billed': 'issue_ads'}.get(lead, lead)
        others = [{k: v for k, v in r.items() if k != 'note'} for r in rows
                  if r.get('kind') in ('ads_for', 'ads_against', 'issue_ads') and r['kind'] != lead_row]
        first = []
        if lead == 'tv_billed':
            lead_value = issue['tv_invoiced_usd']
            texts['kicker'] = "TV ADS UNDER THE SENATOR'S NAME" if senate else "TV ADS UNDER THE REPRESENTATIVE'S NAME"
            texts['number'] = disp['tv_invoiced_usd']
            texts['number_label'] = [('of TV time billed by invoice', 0)]
            texts['number_note'] = 'Paid by Public First Action. ' + paid
            line = [('Issue ads' + (f' that stations labelled “{issue["label"]}”' if issue['label'] else '')
                     + (f', {issue["flight"]}' if issue['flight'] else ''), '')]
            if issue['tv_ordered_no_invoice_usd'] > 0:
                line += [('; ', ''), (disp['tv_ordered_no_invoice_usd'], 'b'), (' more ordered, no invoice found.', '')]
            else:
                line += [('.', '')]
            first.append({'bullet': 'ink', 'kind': 'issue_ads', 'text': line})
            if issue['google_high_usd'] > 0:
                first.append({'bullet': 'ink', 'kind': 'issue_ads_google', 'text': [
                    ("Google's political-ads list: ", ''), (disp['google_low_usd'], 'b'), (' to ', ''),
                    (disp['google_high_usd'], 'b'), ('.', '')]})
            bar_label, panel_title = 'TV time billed', "Public First Action's TV time and the gifts, on one scale"
        else:
            word = 'for' if lead == 'ads_for' else 'against'
            lead_value = ads_for if lead == 'ads_for' else ads_against
            texts['kicker'] = f'ADS {word.upper()} ' + ('THE SENATOR' if senate else 'THE REPRESENTATIVE')
            texts['number'] = disp[lead]
            texts['number_label'] = [(f'of ads {word} {name}', 0)]
            texts['number_note'] = (f'Reported to the FEC by the {disp["n_rule"]} committees that got half or more of '
                                    'their money from Public First Action. ' + paid)
            bar_label = f'Ads {word} {name}'
            panel_title = f'The {disp["n_rule"]} committees\' ads and the gifts, on one scale'
        kinds = [f'{disp[c]} {w}' for w, c in (('employees', 'a_employees'), ('PAC', 'a_pac'), ('lobbyists', 'a_lobbyists'))
                 if a[c] > 0]
        gifts = [('Gifts: ', ''), (disp['a_direct'], 'b'),
                 (" from Anthropic's side" + (f' ({", ".join(kinds)})' if kinds else '') + ', ', ''),
                 (disp['n_direct'], 'b'), (" from Nvidia's side.", '')]
        rows = first + others + [{'bullet': 'accent', 'kind': 'gifts', 'text': gifts}]
        panel = None
        if panel_on:
            panel = {'title': panel_title, 'scale_max': str(max(lead_value, a['a_direct'], n['n_direct'])),
                     'bars': [{'side': 'Ads', 'label': bar_label, 'total': texts['number'], 'colour': 'ad_kinds',
                               'kinds': [[lead, str(lead_value)]]},
                              {'side': 'Anthropic', 'label': "Gifts, Anthropic's side", 'total': disp['a_direct'],
                               'colour': 'a_kinds', 'kinds': [['gifts', str(a['a_direct'])]]},
                              {'side': 'Nvidia', 'label': "Gifts, Nvidia's side", 'total': disp['n_direct'],
                               'colour': 'n_kinds', 'kinds': [['gifts', str(n['n_direct'])]]}],
                     'key': []}
        foot += ' ' + STATEMENT
    spec = {'kind': 'member', 'member_key': key, 'bioguide': m['bioguide'], 'name': name, 'texts': texts, 'rows': rows,
            'panel': panel, 'foot_bold': foot_bold, 'foot': foot, 'sources_sha256': src.sums_sha, 'source_label': src.label,
            'ads_in_took': False, 'lead': lead,
            'took_sum': {'anthropic': {'parts': ['a_employees', 'a_pac', 'a_lobbyists'], 'total': 'a_direct'},
                         'nvidia': {'parts': ['n_employees', 'n_pac', 'n_lobbyists'], 'total': 'n_direct'}}}
    spec['numbers'] = N.rows
    return spec, m


NUMWORDS = {1: 'one', 2: 'two', 3: 'three', 4: 'four', 5: 'five', 6: 'six', 7: 'seven', 8: 'eight', 9: 'nine'}


def rule_committees_of(src):
    """Ruling 2: the committees that got half or more of their money from Public First Action
    (spending_committees.tsv share_public_first_action_pct >= 50), the rule of figure/ads.png."""
    return [c for c in src.rows('tables/spending_committees.tsv') if D(c['share_public_first_action_pct']) >= 50]


def counted_ads(src, key):
    """(ads_for, ads_against, rule_committees) by the rule: the project's own counted columns of spending_politicians.tsv
    (from each committee's first receipt from Public First Action); 0 and 0 when the member has no row there."""
    rc = rule_committees_of(src)
    pol = next((r for r in src.rows('tables/spending_politicians.tsv') if r['member_key'] == key), None)
    if not pol:
        return D(0), D(0), rc
    ids = {c['committee_id'] for c in rc}
    used = {x for x in pol['committees_counted'].split(',') if x}
    if used - ids:
        raise Refusal(f'spending_politicians.tsv counts committees outside the half rule for {key}: {sorted(used - ids)}')
    return D(pol['ads_for_counted_usd']), D(pol['ads_against_counted_usd']), rc


def add_common(N, src, cov):
    texts = {r['key']: r['text'] for r in src.rows('tables/card_spending_texts.tsv')}
    if STATEMENT not in texts.get('com_sub', ''):
        raise Refusal("Anthropic's statement is not found word for word in card_spending_texts.tsv com_sub; the card is not drawn")
    N.add('statement_40m', "Anthropic's announced sum to Public First Action, in the owner's sentence", '40000000',
          'tables/card_spending_texts.tsv', 'key', 'com_sub', 'text', '$40', method='read: the sentence is found in the cell')
    N.add('ledger_release', 'Frontier Ledger release the ads come from', cov['ledger'][0], cov['ledger'][1], 'line', cov['ledger'][2],
          'text', cov['ledger'][0], method='read: ' + cov['ledger'][3].strip())


def politician_spec(src, who):
    pols = src.rows('tables/spending_politicians.tsv')
    r = resolve(pols, who, key='member_key', bio=None)
    if r['member_key']:
        members = src.rows('tables/member_money_both_sides.tsv')
        mm = next(x for x in members if x['member_key'] == r['member_key'])
        return member_spec(src, member=mm)
    T = 'tables/spending_politicians.tsv'
    N = Nums(src.sums_sha)
    cov = coverage(src)
    name = r['name']
    keyc, key = 'name', name
    disp = {}
    for c, what in [('gifts_anthropic_side_usd', 'gifts on lines naming Anthropic as employer, to the candidate\'s committee'),
                    ('gifts_nvidia_side_usd', 'gifts on lines naming Nvidia as employer, to the candidate\'s committee'),
                    ('ads_for_counted_usd', f'ads for {name} by committees with half or more of their money from Public First Action'),
                    ('ads_against_counted_usd', f'ads against {name} by committees with half or more of their money from Public First Action'),
                    ('ads_against_opponents_counted_usd', f'ads against opponents of {name} in the same race, by the same rule')]:
        # round 3: an ads sum that is zero prints no line, so it is no number of the card; the sums of committees
        # below the half rule stand in NOTES.md only (ruling 2)
        if c.startswith('ads_') and D(r[c]) == 0:
            continue
        disp[c] = N.add(c, what, r[c], T, keyc, key, c, usd(r[c]))
    add_common(N, src, cov)
    rc = rule_committees_of(src)
    used = {x for x in r['committees_counted'].split(',') if x}
    if used - {c['committee_id'] for c in rc}:
        raise Refusal(f'spending_politicians.tsv counts committees outside the half rule for {name}: '
                      f'{sorted(used - {c["committee_id"] for c in rc})}')
    n_rule = ''
    if any(k.startswith('ads_') for k in disp):   # the count of committees is a number of the card only beside an ads line
        n_rule = N.add('n_rule', 'committees with half or more of their money from Public First Action (share_public_first_action_pct >= 50)',
                       len(rc), 'tables/spending_committees.tsv', '*', '*', 'share_public_first_action_pct',
                       NUMWORDS.get(len(rc), str(len(rc))), method='computed: rows with share_public_first_action_pct >= 50')
    N.add('role', 'the race', r['role'], T, keyc, key, 'role', r['role'].replace('candidate, ', ''), method='cell-text')
    since_disp = ap_date(cov['since'][0])
    N.add('since', 'gifts counted from this date', cov['since'][0], cov['since'][1], 'line', cov['since'][2], 'text', since_disp,
          method='read: ' + cov['since'][3].strip())
    N.add('filings_to', 'filings received to this date', cov['filings_to'][0], cov['filings_to'][1], 'line', cov['filings_to'][2],
          'text', cov['filings_to'][0], method='read: ' + cov['filings_to'][3].strip())
    ga, gn = D(r['gifts_anthropic_side_usd']), D(r['gifts_nvidia_side_usd'])
    af = D(r['ads_for_counted_usd']) + D(r['ads_for_not_counted_usd'])
    texts = {'kicker': 'ANTHROPIC, NVIDIA & THE CANDIDATES · GIFTS', 'headline': name,
             'sub': f'Candidate, {r["role"].replace("candidate, ", "")}; not a sitting member',
             'number': disp['gifts_anthropic_side_usd'], 'number_label': [('from ', 0), ('people who name Anthropic as employer', 1)],
             'number_note': f'Gifts to the candidate\'s committee since {since_disp}.'}
    rows = [{'bullet': 'slate', 'text': [(disp['gifts_nvidia_side_usd'], 'b'), (' from people who name Nvidia as employer.', '')]}]
    # round 3: no line of zeros (b); the wording of ruling 6; ads of committees below the half rule stand in NOTES.md
    # only (ruling 2), as on a member's card
    by = f', reported to the FEC by the {n_rule} committees that got half or more of their money from Public First Action.'
    for col, kind, words in [('ads_for_counted_usd', 'ads_for', f' of ads for {name}'),
                             ('ads_against_counted_usd', 'ads_against', f' of ads against {name}'),
                             ('ads_against_opponents_counted_usd', 'ads_against_opponents',
                              f' of ads against opponents of {name} in the same race')]:
        if D(r[col]) > 0:
            rows.append({'bullet': 'ink', 'kind': kind, 'text': [
                (disp[col], 'b'), (words + (', by the same committees.' if len(rows) > 1 else by), '')]})
    ads_drawn = len(rows) > 1
    if ads_drawn:
        rows[-1]['note'] = STATEMENT
        texts['kicker'] += ' AND ADS'
    panel = None
    if ga or gn:
        panel = {'title': 'Gifts from each side, on one scale', 'scale_max': str(max(ga, gn)),
                 'bars': [{'side': 'Anthropic', 'label': "Anthropic's side", 'total': disp['gifts_anthropic_side_usd'], 'colour': 'a_kinds',
                           'kinds': [['employees', str(ga)]]},
                          {'side': 'Nvidia', 'label': "Nvidia's side", 'total': disp['gifts_nvidia_side_usd'], 'colour': 'n_kinds',
                           'kinds': [['employees', str(gn)]]}],
                 'key': ['employees']}
    foot = (f'Sources: FEC filings received to {cov["filings_to"][0]}; gifts since {since_disp}, on lines naming the company '
            f'as employer.' + (' Ads: independent expenditures (ads, mail, texts, canvassing).' if ads_drawn else ''))
    spec = {'kind': 'politician', 'member_key': '', 'bioguide': '', 'name': name, 'texts': texts, 'rows': rows, 'panel': panel,
            'foot_bold': "A person's gift is that person's own money." + (
                ' An ad is the spending of the group that bought it.' if ads_drawn else ''),
            'foot': foot, 'sources_sha256': src.sums_sha, 'source_label': src.label, 'ads_in_took': False,
            'took_sum': {'anthropic': {'parts': ['gifts_anthropic_side_usd'], 'total': 'gifts_anthropic_side_usd'},
                         'nvidia': {'parts': ['gifts_nvidia_side_usd'], 'total': 'gifts_nvidia_side_usd'}}}
    spec['numbers'] = N.rows
    return spec, r


# ---------------------------------------------------------------------------------------------------------------------
# drawing (PIL)
def fonts(fdir=FONTS_DEFAULT):
    from PIL import ImageFont
    if not fdir:
        raise Refusal(f'no fonts folder: pass --fonts DIR (it holds {STYLE["serif"]} and {STYLE["sans"]})')
    fdir = Path(fdir)
    cache = {}

    def get(fam, size, wght):
        k = (fam, size, wght)
        if k not in cache:
            f = ImageFont.truetype(str(fdir / STYLE[fam]), size)
            axes = f.get_variation_axes()
            vals = []
            for ax in axes:
                nm = ax['name'].decode() if isinstance(ax['name'], bytes) else ax['name']
                if nm.lower().startswith('weight'):
                    vals.append(wght)
                elif nm.lower().startswith('optical'):
                    vals.append(max(ax['minimum'], min(ax['maximum'], size if fam == 'serif' else ax['maximum'])))
                else:
                    vals.append(ax['default'])
            f.set_variation_by_axes(vals)
            cache[k] = f
        return cache[k]
    return get


class Canvas:
    """Records every text box and block drawn, so that check can measure overlap and type size."""

    def __init__(self, get):
        self.get = get
        self.ops = []      # (kind, args)
        self.boxes = []    # (label, x0, y0, x1, y1, size)
        self.blocks = []   # (name, x0, y0, x1, y1)

    def text_w(self, fam, size, wght, s):
        return self.get(fam, size, wght).getlength(s)

    def text(self, x, y, s, fam, size, wght, fill, label=''):
        f = self.get(fam, size, wght)
        x0, y0, x1, y1 = f.getbbox(s, anchor='ls')
        self.ops.append(('text', (x, y, s, fam, size, wght, fill)))
        self.boxes.append((label or s[:30], x + x0, y + y0, x + x1, y + y1, size))
        return x + f.getlength(s)

    def rect(self, x0, y0, x1, y1, fill):
        self.ops.append(('rect', (x0, y0, x1, y1, fill)))

    def runs(self, x, y, maxw, runs, size, lh, fill, bold_fill, label, wght=400, bwght=700):
        """Ragged-right wrap of [(text, 'b'|'')] runs; returns y of the last baseline."""
        words = []
        for t, st in runs:
            for i, w in enumerate(re.split(r'(\s+)', t)):
                if w == '':
                    continue
                words.append((w, st))
        lines, cur, curw = [], [], 0.0
        for w, st in words:
            fam_w = bwght if st == 'b' else wght
            ww = self.text_w('sans', size, fam_w, w)
            if w.isspace():
                if cur:
                    cur.append((w, st, ww)); curw += ww
                continue
            if cur and curw + ww > maxw:
                while cur and cur[-1][0].isspace():
                    curw -= cur[-1][2]; cur.pop()
                lines.append(cur); cur, curw = [], 0.0
            cur.append((w, st, ww)); curw += ww
        if cur:
            lines.append(cur)
        yy = y
        for li, line in enumerate(lines):
            xx = x
            # merge runs of same style
            merged = []
            for w, st, ww in line:
                if merged and merged[-1][1] == st:
                    merged[-1][0] += w
                else:
                    merged.append([w, st])
            for t, st in merged:
                xx = self.text(xx, yy, t, 'sans', size, bwght if st == 'b' else wght, bold_fill if st == 'b' else fill, label=f'{label}:{li}')
            if li < len(lines) - 1:
                yy += lh
        return yy, len(lines)

    def render(self, W, H):
        from PIL import Image, ImageDraw
        im = Image.new('RGB', (W, H), STYLE['paper'])
        dr = ImageDraw.Draw(im)
        for kind, a in self.ops:
            if kind == 'rect':
                x0, y0, x1, y1, fill = a
                dr.rectangle([round(x0), round(y0), round(x1) - 1, round(y1) - 1], fill=fill)
            else:
                x, y, s, fam, size, wght, fill = a
                dr.text((round(x), round(y)), s, font=self.get(fam, size, wght), fill=fill, anchor='ls')
        return im


def layout(spec, get, W=None, S=None):
    S = S or STYLE
    W = W or S['W']
    M = S['MARGIN']
    cw = W - 2 * M
    cv = Canvas(get)
    y = M + S['kicker']
    t = spec['texts']
    # kicker, letter-spaced capitals
    x = M
    for ch in t['kicker']:
        x = cv.text(x, y, ch, 'sans', S['kicker'], 600, S['muted'], label='kicker') + S['kicker'] * 0.10
    cv.blocks.append(('kicker', M, y - S['kicker'], x, y + 20))
    y += 44
    cv.rect(M, y, W - M, y + S['hair'], S['line'])
    y += S['hair'] + 70
    # headline: Newsreader, fitted to one line
    hs = S['headline']
    while hs > S['headline_min'] and cv.text_w('serif', hs, S['serif_wght'], t['headline']) > cw:
        hs -= 4
    if cv.text_w('serif', hs, S['serif_wght'], t['headline']) > cw:
        raise Refusal(f'the name "{t["headline"]}" does not fit on one line at {hs} px')
    y += int(hs * 0.80)
    y0 = y - hs
    cv.text(M, y, t['headline'], 'serif', hs, S['serif_wght'], S['ink'], label='headline')
    cv.blocks.append(('headline', M, y0, W - M, y + int(hs * 0.25)))
    y += int(hs * 0.25) + 30 + S['sub']
    yb, nl = cv.runs(M, y, cw, [(t['sub'], '')], S['sub'], int(S['sub'] * 1.3), S['ink2'], S['ink2'], 'sub')
    cv.blocks.append(('sub', M, y - S['sub'], W - M, yb + 25))
    y = yb + S['gap'] + 30
    # THE NUMBER with its accent bar
    top = y
    nx = M + S['accent_bar'] + 90
    y += int(S['number'] * 0.74)
    cv.text(nx, y, t['number'], 'serif', S['number'], S['serif_wght'], S['ink'], label='number')
    y += 60 + S['label']
    xx = nx
    ls = S['label']
    whole = ''.join(s for s, _ in t['number_label'])
    while ls > S['min_text_px'] + 10 and cv.text_w('sans', ls, 600, whole) > W - M - nx:
        ls -= 4      # a long label (ads for a long name) is set smaller, never under the smallest type
    if cv.text_w('sans', ls, 600, whole) > W - M - nx:
        raise Refusal(f'the line under the number does not fit at {ls} px: "{whole}"')
    for s, acc in t['number_label']:
        xx = cv.text(xx, y, s, 'sans', ls, 600, S['accent_text'] if acc else S['ink'], label='number_label')
    y += 40 + S['body']
    yb, nl = cv.runs(nx, y, W - M - nx, [(t['number_note'], '')], S['body'], int(S['body'] * 1.36), S['ink2'], S['ink2'], 'number_note')
    y = yb + 34
    cv.rect(M, top, M + S['accent_bar'], y, S[t.get('number_bar') or 'accent'])
    cv.blocks.append(('number', M, top, W - M, y))
    y += S['gap']
    # THE COUNT PANEL
    if spec.get('panel'):
        p = spec['panel']
        cv.rect(M, y, W - M, y + S['hair'], S['line'])
        y += S['hair'] + 60 + S['small']
        cv.text(M, y, p['title'], 'sans', S['small'], 600, S['muted'], label='panel_title')
        y += 50
        labw = max(cv.text_w('sans', S['body'], 600, b['label']) for b in p['bars']) + 50
        valw = max(cv.text_w('sans', S['body'], 700, b['total']) for b in p['bars']) + 40
        bx0, bx1 = M + labw, W - M - valw
        smax = D(p['scale_max'])
        for b in p['bars']:
            pt = y
            cols = S[b['colour']]
            cy = y + S['bar_h'] // 2
            cv.text(M, cy + int(S['body'] * 0.36), b['label'], 'sans', S['body'], 600, S['ink'], label='bar_label')
            cv.rect(bx0, y, bx1, y + S['bar_h'], S['soft'])
            x = bx0
            tot = sum(D(v) for _, v in b['kinds'])
            for i, (k, v) in enumerate(b['kinds']):
                v = D(v)
                if v <= 0 or smax <= 0:
                    continue
                wpx = float(v / smax) * (bx1 - bx0)
                wpx = max(wpx, 6.0)
                cv.rect(x, y, x + wpx, y + S['bar_h'], cols[i])
                x += wpx
                if i < len(b['kinds']) - 1:
                    cv.rect(x, y, x + 6, y + S['bar_h'], S['paper'])
                    x += 6
            endx = x if tot > 0 else bx0
            cv.text(endx + 24, cy + int(S['body'] * 0.36), b['total'], 'sans', S['body'], 700, S['ink'], label='bar_value')
            y += S['bar_h'] + 34
            cv.blocks.append((f'bar_{b["side"]}', M, pt, W - M, y - 10))
        # key: swatches of both sides' tints per kind (an ads-lead panel has whole bars and no key)
        if p['key']:
            y += S['small'] + 6
            x = M
            sw = int(S['small'] * 0.62)
            for i, k in enumerate(p['key']):
                need = 2 * sw + 8 + 18 + cv.text_w('sans', S['small'], 400, k) + 50
                if x + need > W - M:
                    x = M; y += int(S['small'] * 1.45)
                cv.rect(x, y - sw, x + sw, y, S['a_kinds'][i])
                cv.rect(x + sw + 8, y - sw, x + 2 * sw + 8, y, S['n_kinds'][i])
                x = cv.text(x + 2 * sw + 26, y, k, 'sans', S['small'], 400, S['ink2'], label='key') + 50
            cv.blocks.append(('panel', M, y - S['small'] - 4, W - M, y + 24))
            y += 70
        else:
            y += 30
    # ROWS
    bullet_col = {'accent': S['accent'], 'slate': S['slate'], 'ink': S['ink2']}
    for i, r in enumerate(spec['rows']):
        cv.rect(M, y, W - M, y + S['hair'], S['line'])
        y += S['hair'] + S['pad'] + S['body']
        rt = y - S['body']
        bs = int(S['body'] * 0.42)
        cv.rect(M, y - int(S['body'] * 0.52), M + bs, y - int(S['body'] * 0.52) + bs, bullet_col[r['bullet']])
        tx = M + bs + 50
        yb, nl = cv.runs(tx, y, W - M - tx, r['text'], S['body'], int(S['body'] * 1.36), S['ink'], S['ink'], f'row{i}')
        if r.get('note'):
            yb += int(S['small'] * 1.5)
            yb, nl = cv.runs(tx, yb, W - M - tx, [(r['note'], '')], S['small'], int(S['small'] * 1.36), S['muted'], S['muted'], f'row{i}_note')
        y = yb + S['pad']
        cv.blocks.append((f'row{i}', M, rt, W - M, y - 12))
    if spec['texts'].get('plain'):
        cv.rect(M, y, W - M, y + S['hair'], S['line'])
        y += S['hair'] + 50 + S['body']
        yb, _ = cv.runs(M, y, cw, [(spec['texts']['plain'], 'b')], S['body'], int(S['body'] * 1.36), S['ink'], S['ink'], 'plain')
        y = yb + 50
    # FOOT
    cv.rect(M, y, W - M, y + S['hair'], S['line'])
    y += S['hair'] + 50 + S['small']
    ft = y - S['small']
    yb, _ = cv.runs(M, y, cw, [(spec['foot_bold'], 'b')], S['small'], int(S['small'] * 1.36), S['ink2'], S['ink2'], 'foot_bold', bwght=700)
    y = yb + int(S['small'] * 1.36)
    yb, _ = cv.runs(M, y, cw, [(spec['foot'], '')], S['small'], int(S['small'] * 1.36), S['muted'], S['muted'], 'foot')
    cv.blocks.append(('foot', M, ft, W - M, yb + 25))
    H = max(S['MIN_H'], int(yb + 30 + M))
    return cv, H


def draw(spec, outdir, fdir=FONTS_DEFAULT):
    from PIL import Image
    get = fonts(fdir)
    W = STYLE['W']
    for preset in PRESETS:
        cv, H = layout(spec, get, S=dict(STYLE, **preset))
        if H <= W * STYLE['MAX_RATIO']:
            break
    if H > W * STYLE['MAX_RATIO']:
        raise Refusal(f'the card would be {W} by {H} ({H / W:.3f} times as tall as wide); the rule allows 1.25: '
                      'split the material or cut rows; it is not stretched')
    im = cv.render(W, H)
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    meta = {'Software': 'member_card.py'}
    from PIL import PngImagePlugin
    info = PngImagePlugin.PngInfo()
    for k, v in meta.items():
        info.add_text(k, v)
    im.save(outdir / 'CARD.png', pnginfo=info, optimize=False)
    for w in (1200, 430, 390):
        im.resize((w, round(H * w / W)), Image.LANCZOS).save(outdir / f'CARD_{w}.png', optimize=False)
    measure = {'W': W, 'H': H, 'boxes': cv.boxes, 'blocks': cv.blocks,
               'fonts': {k: str(Path(fdir) / STYLE[k]) for k in ('serif', 'sans')},
               'font_names': {k: list(get(k, 100, 400).getname()) for k in ('serif', 'sans')},
               'font_sha256': {k: sha((Path(fdir) / STYLE[k]).read_bytes()) for k in ('serif', 'sans')}}
    (outdir / 'MEASURE.json').write_text(json.dumps(measure, indent=0) + '\n', encoding='utf-8')
    return H


# ---------------------------------------------------------------------------------------------------------------------
# texts of the card (for checks), DATA.tsv, NOTES, caption facts, the repository entry
def card_strings(spec):
    t = spec['texts']
    out = [t['kicker'], t['headline'], t['sub'], t['number'], ''.join(s for s, _ in t['number_label']), t['number_note']]
    if t.get('plain'):
        out.append(t['plain'])
    for r in spec['rows']:
        out.append(''.join(s for s, _ in r['text']))
        if r.get('note'):
            out.append(r['note'])
    if spec.get('panel'):
        p = spec['panel']
        out.append(p['title'])
        out += [b['label'] for b in p['bars']] + [b['total'] for b in p['bars']] + p['key']
    out += [spec['foot_bold'], spec['foot']]
    return out


DATA_COLS = ['id', 'what', 'value', 'display', 'table', 'row_key_column', 'row_key', 'column', 'method', 'sources_sha256']


def write_data(spec, path):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=DATA_COLS, delimiter='\t', lineterminator='\n')
        w.writeheader()
        for r in spec['numbers']:
            w.writerow(r)


def spec_json(spec):
    s = dict(spec)
    s['texts'] = dict(spec['texts'])
    s['texts']['number_label'] = [list(x) for x in spec['texts']['number_label']]
    s['rows'] = [dict(r, text=[list(x) for x in r['text']]) for r in spec['rows']]
    return json.dumps(s, indent=1, ensure_ascii=False, sort_keys=True) + '\n'


def posts_naming(name, posts_path, member=None):
    """His (kevinnbass) earlier posts naming this person by full name, by first-and-last name, or by an @handle that
    holds the last name. Returns (hits, n_searched, latest_utc)."""
    csv.field_size_limit(10 ** 9)
    toks = [t for t in re.sub(r'"[^"]*"', ' ', name).replace(',', ' ').split() if t]
    toks_nomid = [t for t in toks if not re.fullmatch(r'[A-Z]\.', t) and t not in ('Jr.', 'Sr.', 'II', 'III', 'IV')]
    last = toks_nomid[-1] if toks_nomid else name
    first = toks_nomid[0] if toks_nomid else ''
    nick = re.findall(r'"([^"]+)"', name)
    pats = [re.compile(re.escape(name), re.I)]
    if first and last and first != last:
        pats.append(re.compile(r'\b' + re.escape(first) + r'\s+' + re.escape(last) + r'\b', re.I))
    for nk in nick:
        pats.append(re.compile(r'\b' + re.escape(nk) + r'\s+' + re.escape(last) + r'\b', re.I))
    pats.append(re.compile(r'\b(?:Sen\.|Senator|Rep\.|Representative|Congressman|Congresswoman)\s+' + re.escape(last) + r'\b', re.I))
    lastl = re.sub(r'[^a-z]', '', last.lower())
    handle_pat = re.compile(r'@(\w+)')
    hits, n, latest = [], 0, ''
    with open(posts_path, encoding='utf-8') as f:
        for r in csv.DictReader(f, delimiter='\t'):
            if r['handle'] != 'kevinnbass':
                continue
            n += 1
            latest = max(latest, r['created_utc'])
            txt = r['text']
            how = None
            for p in pats:
                mm = p.search(txt)
                if mm:
                    how = f'name "{mm.group(0)}"'
                    break
            if not how and len(lastl) >= 4:
                for h in handle_pat.findall(txt):
                    if lastl in h.lower():
                        how = f'handle @{h}'
                        break
            if how:
                hits.append({'post_id': r['post_id'], 'created_utc': r['created_utc'], 'url': r['url'], 'how': how,
                             'bookmarks': r.get('bookmarks', ''), 'text': txt.replace('\\n', ' ')[:240]})
    return hits, n, latest


def notes_md(spec, src, row, posts_path):
    L = [f'# NOTES for the card of {spec["name"]} (for the account owner and the supervisor; never on the card)', '',
         f'Snapshot: {src.root} (SHA256SUMS sha256 {src.sums_sha}).', '']
    L.append('## Where the comparison columns differ (the tables\' owner checks; the card prints the first figure)')
    diffs = 0
    if spec['kind'] == 'member':
        for card_c, cmp_c in [('a_employees', 'a_employees_replay'), ('n_employees', 'n_employees_replay'),
                              ('a_employees', 'ledger_employees'), ('a_pac', 'ledger_anthropac'), ('a_lobbyists', 'ledger_lobbyists')]:
            if D(row[card_c]) != D(row[cmp_c]):
                diffs += 1
                L.append(f'- {card_c} {usd(row[card_c])} (card) against {cmp_c} {usd(row[cmp_c])}: differs by '
                         f'{usd(abs(D(row[card_c]) - D(row[cmp_c])))}.')
        pol = next((r for r in src.rows('tables/spending_politicians.tsv') if r['member_key'] == row['member_key']), None)
        if pol:
            cf = D(pol['ads_for_counted_usd']); ca = D(pol['ads_against_counted_usd'])
            nf = D(pol['ads_for_not_counted_usd']); na = D(pol['ads_against_not_counted_usd'])
            if cf != D(row['pfa_ads_for']) or ca != D(row['pfa_ads_against']):
                diffs += 1
                L.append(f'- Ads: the card prints the rule\'s count (spending_politicians.tsv, a committee with half or more of its '
                         f'money from Public First Action, from its first receipt): for {usd(cf)}, against {usd(ca)}. The member '
                         f'table\'s pfa_ads_for {usd(row["pfa_ads_for"])} and pfa_ads_against {usd(row["pfa_ads_against"])} count all '
                         f'committees Public First Action paid; below the rule: for {usd(nf)}, against {usd(na)}.')
            if D(pol['gifts_anthropic_side_usd']) != D(row['a_direct']) or D(pol['gifts_nvidia_side_usd']) != D(row['n_direct']):
                diffs += 1
                L.append(f'- spending_politicians.tsv gifts {usd(pol["gifts_anthropic_side_usd"])} / {usd(pol["gifts_nvidia_side_usd"])} '
                         f'against the card\'s {usd(row["a_direct"])} / {usd(row["n_direct"])}.')
    if not diffs:
        L.append('- none: every comparison column equals the card\'s figure.')
    L += ['', '## What the tables do not cover (from the project\'s own words)']
    cov = coverage(src)
    L.append(f'- Filings: {cov["filings_to"][3].strip()} ({cov["filings_to"][1]} line {cov["filings_to"][2]}).')
    L.append(f'- Gifts since {cov["since"][0]}; roster of {cov["roster"][0]} ({cov["since"][1]}).')
    summ = src.text('tables/member_money_summary.txt').splitlines()
    for l in summ:
        if l.startswith('employee money in category members not in a single member row'):
            L.append(f'- Not in any member\'s row: {l} (member_money_summary.txt).')
    if spec['kind'] == 'member':
        L += ['', '## Ads naming this member, every committee Public First Action paid (ruling 2: only those at half or more print)']
        com = {c['committee_id']: c for c in src.rows('tables/spending_committees.tsv')}
        rows_ads = [r for r in src.rows('tables/committee_ads_by_candidate.tsv')
                    if r['member_key'] == row['member_key'] and r['committee_id'] in com]
        for r in rows_ads:
            c = com[r['committee_id']]
            kept = D(c['share_public_first_action_pct']) >= 50
            L.append(f'- {c["committee"]} ({r["committee_id"]}): {usd(r["dollars"])} {r["for_or_against"]}, {r["first_date"]} to '
                     f'{r["last_date"]}; {D(c["share_public_first_action_pct"]):.1f}% of its money from Public First Action '
                     f'(first receipt {c["first_receipt_from_public_first_action"]}): '
                     + ('at or over half, on the card from that first receipt' if kept else 'below half, NOT on the card'))
        if not rows_ads:
            L.append('- none: no committee Public First Action paid reported ads naming this member '
                     f'({len(com)} committees in spending_committees.tsv searched).')
        cf_, ca_ = counted_ads(src, row['member_key'])[:2]
        drawn = [w for w, k in (('for', 'ads_for'), ('against', 'ads_against'))
                 if spec.get('lead') == k or any(x.get('kind') == k for x in spec['rows'])]
        L.append(f'- Under the rule: for {usd(cf_)}, against {usd(ca_)}. On the card: '
                 + ('no ads row (both zero, ruling 6).' if not drawn else
                    'the line of ads ' + ' and the line of ads '.join(drawn)
                    + ('.' if len(drawn) == 2 else '; no line for the side that is zero.')))
    else:
        L += ['', '## Ads naming this candidate (ruling 2: only the committees at half or more print)']
        L.append(f'- Under the rule: for {usd(row["ads_for_counted_usd"])}, against {usd(row["ads_against_counted_usd"])}, '
                 f'against opponents in the same race {usd(row["ads_against_opponents_counted_usd"])} '
                 f'(committees counted: {row["committees_counted"] or "none"}). A sum that is zero has no line on the card.')
        L.append('- Below the rule, NOT on the card (committees Public First Action paid that got less than half of their money '
                 f'from it): for {usd(row["ads_for_not_counted_usd"])}, against {usd(row["ads_against_not_counted_usd"])}.')
    L.append('- Ads on a card are independent expenditures of the committees that got half or more of their money from Public '
             f'First Action (Frontier Ledger release {cov["ledger"][0]}): '
             + ', '.join(c['committee'] for c in rule_committees_of(src)) + '. Issue advertising from stations\' files '
             'is measured only for the members in spending_issue_ads.tsv ('
             + ', '.join(r['member_key'] for r in src.rows('tables/spending_issue_ads.tsv')) + ').')
    L.append('- The rank counts Anthropic-side gifts only (a_direct), over the 533 rows; ads do not enter it.')
    L += ['', '## His earlier posts that name this person (a member he has answered is not offered twice)']
    try:
        if not posts_path:
            raise FileNotFoundError('no posts table given')
        hits, n, latest = posts_naming(spec['name'], posts_path)
        if hits:
            for h in hits:
                L.append(f'- {h["created_utc"]} {h["url"]} ({h["how"]}; bookmarks {h["bookmarks"]}): {h["text"]}')
        else:
            L.append(f'- none found among {n:,} posts of his searched')
        L.append(f'- searched: {posts_path} ({n:,} posts of his, latest {latest}); by full name, first and last name, '
                 '"Sen./Rep. <last name>", and any @handle holding the last name.')
    except FileNotFoundError:
        L.append(f'- NOT SEARCHED: {posts_path} not found' if posts_path else '- NOT SEARCHED: no posts table was given (--posts FILE)')
    return '\n'.join(L) + '\n'


def caption_facts(spec, row):
    t = spec['texts']
    name = spec['name']
    num = {r['id']: r['display'] for r in spec['numbers']}
    out = []
    if spec['kind'] == 'member':
        out.append(f'{name}, {t["sub"]}, has {num["a_direct"]} in gifts since {num["since"]} from Anthropic\'s side: '
                   f'{num["a_employees"]} from people who name Anthropic as employer, {num["a_pac"]} from Anthropic\'s PAC and '
                   f'{num["a_lobbyists"]} from lobbyists on Anthropic\'s reports.')
        if D(row['a_direct']) > 0:
            out.append(t.get('rank_note', t['number_note']).replace(f'Gifts since {num["since"]}: ', 'That is ', 1))
        out.append(f'From Nvidia\'s side: {num["n_direct"]} ({num["n_employees"]} from people who name Nvidia as employer, '
                   f'{num["n_pac"]} from Nvidia\'s PAC, {num["n_lobbyists"]} from lobbyists on Nvidia\'s reports).')
        parts = [f'{num[c]} of ads {w} {name}' for c, w in (('ads_for', 'for'), ('ads_against', 'against')) if c in num]
        if parts:   # ruling 6: no ads sentence when the member has none under ruling 2's rule; round 3: no sum of zero
            out.append(f'The {num["n_rule"]} committees that got half or more of their money from Public First Action reported '
                       + ' and '.join(parts) + ' to the FEC.')
        if 'tv_invoiced_usd' in num:
            s = (f'Public First Action paid for issue ads on TV that stations labelled “{num["station_label"]}”'
                 + (f', {num["flight"]}' if 'flight' in num else '') + f': {num["tv_invoiced_usd"]} invoiced by stations')
            if num.get('tv_ordered_no_invoice_usd', '$0') != '$0':
                s += f' and {num["tv_ordered_no_invoice_usd"]} more ordered with no invoice on file'
            if num.get('google_high_usd', '$0') != '$0':
                s += f'; Google\'s political-ads list gives {num["google_low_usd"]} to {num["google_high_usd"]}'
            out.append(s + '.')
    else:
        out.append(f'{name} ({t["sub"]}) has {num["gifts_anthropic_side_usd"]} since {num["since"]} from people who name Anthropic '
                   f'as employer and {num["gifts_nvidia_side_usd"]} from people who name Nvidia as employer.')
        parts = [f'{num[c]} of ads {w}' for c, w in (('ads_for_counted_usd', f'for {name}'), ('ads_against_counted_usd', f'against {name}'),
                                                     ('ads_against_opponents_counted_usd', f'against opponents of {name} in the same race'))
                 if c in num]
        if parts:
            out.append(f'The {num["n_rule"]} committees that got half or more of their money from Public First Action reported '
                       + (', '.join(parts[:-1]) + ' and ' + parts[-1] if len(parts) > 1 else parts[0]) + ' to the FEC.')
    return '\n'.join(out) + '\n'


def cut_rows(text, keep):
    lines = text.splitlines()
    return '\n'.join([lines[0]] + [l for i, l in enumerate(lines[1:]) if keep(i, l)]) + '\n'


def make_entry(spec, src, row, outdir):
    """REPO_ENTRY/: the card, DATA.tsv, the rows the card used (cut by script, with the header), their SHA256SUMS,
    the snapshot's SHA256SUMS, this script and a README with the exact command that draws the card again."""
    e = Path(outdir) / 'REPO_ENTRY'
    if e.exists():   # kept: an earlier entry is moved aside under its time
        e.rename(Path(outdir) / f'REPO_ENTRY.before_{utcnow()}_{os.getpid()}')
    (e / 'rows').mkdir(parents=True)
    for n in ('CARD.png', 'CARD.json', 'DATA.tsv', 'CAPTION_FACTS.txt'):
        shutil.copy2(Path(outdir) / n, e / n)
    shutil.copy2(Path(__file__).resolve(), e / 'member_card.py')
    (e / 'SNAPSHOT_SHA256SUMS').write_bytes((src.root / 'SHA256SUMS').read_bytes())
    used = {}
    key = row.get('member_key', '')
    # the members table whole (the rank is computed over all 533 rows), committees whole (their count prints)
    used['tables/member_money_both_sides.tsv'] = src.text('tables/member_money_both_sides.tsv')
    used['tables/spending_committees.tsv'] = src.text('tables/spending_committees.tsv')
    if spec['kind'] == 'politician':
        used['tables/spending_politicians.tsv'] = cut_rows(src.text('tables/spending_politicians.tsv'),
                                                           lambda i, l: l.split('\t')[0] == spec['name'])
    else:
        used['tables/spending_politicians.tsv'] = cut_rows(src.text('tables/spending_politicians.tsv'),
                                                           lambda i, l: len(l.split('\t')) > 2 and l.split('\t')[2] == key and key)
    used['tables/spending_issue_ads.tsv'] = cut_rows(src.text('tables/spending_issue_ads.tsv'), lambda i, l: l.split('\t')[0] == key)
    used['tables/station_documents.tsv'] = cut_rows(src.text('tables/station_documents.tsv'), lambda i, l: l.split('\t')[0] == key)
    used['tables/member_money_summary.txt'] = src.text('tables/member_money_summary.txt')
    used['tables/card_spending_texts.tsv'] = cut_rows(src.text('tables/card_spending_texts.tsv'), lambda i, l: l.split('\t')[0] == 'com_sub')
    cov = coverage(src)
    # the project's own lines the card reads its coverage from: kept at their line numbers, the rest blank
    for rel in ('README.md', 'scripts/member_join.py'):
        want = {c[2] for c in cov.values() if c[1] == rel}
        lines = src.text(rel).splitlines()
        used[rel] = '\n'.join(l if i in want else '' for i, l in enumerate(lines, 1)) + '\n'
    sums = []
    for rel, txt in used.items():
        p = e / 'rows' / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt, encoding='utf-8')
        sums.append(f'{sha(p.read_bytes())}  {rel}')
    (e / 'rows' / 'SHA256SUMS').write_text('\n'.join(sums) + '\n', encoding='utf-8')
    who = spec['member_key'] or spec['name']
    flag = '--member' if spec['kind'] == 'member' else '--politician'
    rd = [f'# {spec["name"]}: a donations card, and how to draw it again', '',
          f'CARD.png is drawn from the rows in `rows/` alone. Each number on it is a line of DATA.tsv: what it is, its value, the '
          f'table, the row and the column it comes from.', '',
          '## Draw it again', '', '```',
          'python3 -I member_card.py redraw . --out redrawn --fonts FONTS_DIR   # needs Python 3 and Pillow',
          '```', '',
          'It checks `rows/SHA256SUMS`, computes the card from the rows and compares the new CARD.json with this one '
          '(exit 0 when equal, 1 when not). The fonts are Newsreader and Inter (SIL Open Font License): FONTS_DIR is a '
          f'folder that holds them as `{STYLE["serif"]}` and `{STYLE["sans"]}`. Without `--fonts` the numbers and words '
          'are still computed and compared; only the picture is not drawn.', '',
          f'First drawn from a frozen copy of the tables (its sums: SNAPSHOT_SHA256SUMS) with `member_card.py make {flag} {who}'
          + (f' --lead {spec["lead"]}' if spec.get('lead', 'gifts') != 'gifts' else '')
          + (' --panel off' if spec.get('lead', 'gifts') != 'gifts' and not spec.get('panel') else '') + '`.', '',
          '## What each number is', '', '| on the card | what it is | table | column |', '|---|---|---|---|']
    for r in spec['numbers']:
        rd.append(f'| {r["display"]} | {r["what"]} | {r["table"]} | {r["column"]} |')
    rd += ['', '## The rows', '',
           '- `rows/tables/member_money_both_sides.tsv`: whole (the rank is over all 533 sitting members).',
           '- `rows/tables/spending_committees.tsv`: whole (the number of committees prints).',
           '- the other tables: the header and this card\'s rows only, cut by script.',
           '- `rows/README.md`, `rows/scripts/member_join.py`: only the lines the card reads its dates from, at their line numbers.']
    (e / 'README.md').write_text('\n'.join(rd) + '\n', encoding='utf-8')
    return e


def make(who, outdir, snapshot=None, politician=False, posts=POSTS_DEFAULT, fdir=FONTS_DEFAULT, lead='auto', panel_on=True):
    outdir = Path(outdir).resolve()
    for root in LIVE_ROOTS:
        if str(outdir).startswith(str(root) + '/') or outdir == root:
            raise Refusal(f'--out {outdir} is inside the source project; the card is written elsewhere')
    snap = Path(snapshot) if snapshot else newest_snapshot()
    src = Source(snap, 'snapshot')
    if politician:
        spec, row = politician_spec(src, who)
    else:
        spec, row = member_spec(src, who, lead=lead, panel_on=panel_on)
    outdir.mkdir(parents=True, exist_ok=True)
    draw(spec, outdir, fdir)
    (outdir / 'CARD.json').write_text(spec_json(spec), encoding='utf-8')
    write_data(spec, outdir / 'DATA.tsv')
    (outdir / 'NOTES.md').write_text(notes_md(spec, src, row, posts), encoding='utf-8')
    (outdir / 'CAPTION_FACTS.txt').write_text(caption_facts(spec, row), encoding='utf-8')
    make_entry(spec, src, row, outdir)
    return spec


def redraw(entry, out=None, fdir=FONTS_DEFAULT):
    entry = Path(entry)
    src = Source(entry / 'rows', 'repository entry')
    old = json.loads((entry / 'CARD.json').read_text(encoding='utf-8'))
    if old['kind'] == 'member':
        old_lead = old.get('lead', 'gifts')     # an entry made before round 5 has no lead: it is a gifts card
        spec, row = member_spec(src, old['member_key'], lead=old_lead,
                                panel_on=not (old_lead != 'gifts' and not old.get('panel')))
        if 'lead' not in old:
            spec.pop('lead', None)
    else:
        spec, row = politician_spec(src, old['name'])
    new = json.loads(spec_json(spec))
    # the sources' hash differs by design (the entry's rows, not the snapshot): compare everything else
    for s in (old, new):
        s.pop('sources_sha256', None); s.pop('source_label', None)
        for r in s['numbers']:
            r.pop('sources_sha256', None)
    same = old == new
    if out:
        out = Path(out); out.mkdir(parents=True, exist_ok=True)
        (out / 'CARD.json').write_text(spec_json(spec), encoding='utf-8')
        try:
            draw(spec, out, fdir)
        except Exception as ex:  # no fonts: the JSON is the reproduction
            print('redraw: picture not drawn:', ex)
    return same, old, new


# ---------------------------------------------------------------------------------------------------------------------
# check
def num_tokens(s):
    return [t.rstrip(',') for t in re.findall(r'\$?\d[\d,]*(?:\.\d+)?(?:st|nd|rd|th)?', s)]


def check_spec_numbers(spec, src=None):
    """Every number printed is a display of DATA; each DATA value equals its table cell (when src given)."""
    probs = []
    displays = {r['display'] for r in spec['numbers']}
    disp_tokens = set()
    for d in displays:
        disp_tokens.update(num_tokens(d))
    for s in card_strings(spec):
        for tok in num_tokens(s):
            if tok not in disp_tokens:
                probs.append(f'number "{tok}" in "{s[:60]}" is in no DATA row')
    if src is not None:
        tabs = {}
        for r in spec['numbers']:
            if r['method'] not in ('cell', 'cell-text'):
                continue
            if r['table'] not in tabs:
                tabs[r['table']] = src.rows(r['table'])
            hit = [x for x in tabs[r['table']] if x.get(r['row_key_column']) == r['row_key']]
            if len(hit) != 1:
                probs.append(f'{r["id"]}: row {r["row_key_column"]}={r["row_key"]} found {len(hit)} times in {r["table"]}')
                continue
            cell = hit[0][r['column']]
            if r['method'] == 'cell-text':
                if cell != r['value']:
                    probs.append(f'{r["id"]}: DATA value {r["value"]} != table cell {cell}')
                continue
            if D(cell) != D(r['value']):
                probs.append(f'{r["id"]}: DATA value {r["value"]} != table cell {cell}')
            if usd(cell) != r['display'] and r['display'].startswith('$'):
                probs.append(f'{r["id"]}: display {r["display"]} != {usd(cell)}')
    return probs


def check_sums(spec, row=None):
    probs = []
    num = {}
    for r in spec['numbers']:
        try:
            num[r['id']] = D(r['value'])
        except Exception:
            pass
    for side, d in spec['took_sum'].items():
        if all(p in num for p in d['parts']) and d['total'] in num:
            if sum(num[p] for p in d['parts']) != num[d['total']]:
                probs.append(f'{side}: kinds {[str(num[p]) for p in d["parts"]]} do not sum to {num[d["total"]]}')
        for p in d['parts'] + [d['total']]:
            if 'ads' in p:
                probs.append(f'{side}: an ads column ({p}) stands in the sum of what the member took')
    if spec.get('ads_in_took'):
        probs.append('ads_in_took is set: ads are added to what the member took')
    if spec.get('panel'):
        for b in spec['panel']['bars']:
            if b['side'] not in ('Anthropic', 'Nvidia', 'Ads'):
                probs.append(f'panel bar of an unknown side {b["side"]}')
            for k, _ in b['kinds']:
                # a bar of gifts holds no ads; ad spending has a bar of its own (side Ads), never a segment of a gifts bar
                if b['side'] != 'Ads' and ('ads' in k or k == 'tv_billed'):
                    probs.append(f'panel bar {b["side"]} holds an ads kind {k}')
                if b['side'] == 'Ads' and k not in ('ads_for', 'ads_against', 'tv_billed'):
                    probs.append(f'the ads bar holds a kind that is no ad spending: {k}')
    return probs


def check_words(spec):
    probs = []
    for s in card_strings(spec):
        low = ' ' + s.lower() + ' '
        for w in WORDS_FORBIDDEN:
            if w in low:
                probs.append(f'forbidden words "{w.strip()}" in "{s[:70]}"')
    return probs


def check_measure(meas):
    probs = []
    W, H = meas['W'], meas['H']
    small = [b for b in meas['boxes'] if b[5] < STYLE['min_text_px']]
    if small:
        probs.append(f'{len(small)} text boxes under {STYLE["min_text_px"]} px')
    M = STYLE['MARGIN']
    for b in meas['boxes']:
        if b[1] < M - 12 or b[2] < 0 or b[3] > W - M + 12 or b[4] > H - 20:  # a glyph's side bearing may overhang a few px
            probs.append(f'text outside the card or its margins: {b}')
            if len(probs) > 5:
                return probs
    bl = meas['blocks']
    for i in range(len(bl)):
        for j in range(i + 1, len(bl)):
            a, b = bl[i], bl[j]
            ox = min(a[3], b[3]) - max(a[1], b[1]); oy = min(a[4], b[4]) - max(a[2], b[2])
            if ox > 0 and oy > 0:
                probs.append(f'blocks overlap: {a[0]} and {b[0]} ({ox:.0f} x {oy:.0f} px)')
    # text boxes of different lines must not overlap one another
    bx = meas['boxes']
    for i in range(len(bx)):
        for j in range(i + 1, len(bx)):
            a, b = bx[i], bx[j]
            if a[0] == b[0]:
                continue
            ox = min(a[3], b[3]) - max(a[1], b[1]); oy = min(a[4], b[4]) - max(a[2], b[2])
            if ox > 1 and oy > 1:
                probs.append(f'text overlaps: "{a[0]}" and "{b[0]}" ({ox:.0f} x {oy:.0f} px)')
                if len(probs) > 20:
                    return probs
    return probs


def check_dir(d, fdir=FONTS_DEFAULT, snapshot=None):
    import subprocess
    d = Path(d)
    res = []
    spec = json.loads((d / 'CARD.json').read_text(encoding='utf-8'))
    spec['texts']['number_label'] = [tuple(x) for x in spec['texts']['number_label']]
    for r in spec['rows']:
        r['text'] = [tuple(x) for x in r['text']]
    shape = SHAPE_CHECK
    if shape and shape.is_file():
        p = subprocess.run([sys.executable, '-I', str(shape), str(d / 'CARD.png')], capture_output=True, text=True)
        res.append(('shape (figure_shape_check.py)', p.returncode == 0, p.stdout.strip()))
    else:
        res.append(('shape (figure_shape_check.py)', False, 'checker not found (member_card_local.json, shape_check)'))
    from PIL import Image
    with Image.open(d / 'CARD.png') as im:
        w, h = im.size
    res.append(('3000 wide, at most 1.25 times as tall', w == 3000 and h <= 3750, f'{w} x {h} ({h / w:.4f})'))
    for v in (1200, 430, 390):
        with Image.open(d / f'CARD_{v}.png') as im:
            res.append((f'phone and page copies {v}', im.size[0] == v, f'{im.size}'))
    meas = json.loads((d / 'MEASURE.json').read_text(encoding='utf-8'))
    mp = check_measure(meas)
    res.append(('no text under 70 px; nothing outside the card or over another block', not mp, '; '.join(mp[:5]) or 'none'))
    src = None
    snap = Path(snapshot) if snapshot else None
    if snap is None:
        snap = d / 'REPO_ENTRY' / 'rows'
    try:
        src = Source(snap, 'snapshot' if snapshot else 'repository entry')
    except Refusal as ex:
        res.append(('sources hold their sums', False, str(ex)))
    if src:
        res.append(('sources hold their sums', True, f'{snap}'))
        npb = check_spec_numbers(spec, src)
        res.append(('every number of CARD.json is in DATA.tsv and equals its table cell', not npb, '; '.join(npb[:5]) or
                    f'{len(spec["numbers"])} numbers'))
        data = list(csv.DictReader(open(d / 'DATA.tsv', encoding='utf-8'), delimiter='\t'))
        same = [{k: r[k] for k in DATA_COLS} for r in data] == [{k: str(r[k]) for k in DATA_COLS} for r in spec['numbers']]
        res.append(('DATA.tsv equals the numbers of CARD.json', same, f'{len(data)} rows'))
    sp = check_sums(spec)
    res.append(('the kinds sum to each side\'s total; no ads in what was taken', not sp, '; '.join(sp) or 'ok'))
    wp = check_words(spec)
    res.append(('words (no "Anthropic gave", "steered", "coordinated", "directed", no pronoun)', not wp, '; '.join(wp) or 'ok'))
    names = meas.get('font_names', {})
    ok = names.get('serif', [''])[0] == 'Newsreader' and names.get('sans', [''])[0] == 'Inter'
    res.append(('fonts loaded were Newsreader and Inter', ok, json.dumps(names)))
    return res


# ---------------------------------------------------------------------------------------------------------------------
# list, specs, sheet
def roster(src):
    members = src.rows('tables/member_money_both_sides.tsv')
    out = []
    for m in members:
        rank, ties, _, _ = side_rank(members, 'a_direct', m['member_key'])
        out.append((rank, m))
    out.sort(key=lambda x: (x[0], -D(x[1]['n_direct']), x[1]['name']))
    return out


def cmd_list(src, top):
    print('rank\tname\tparty-state\tchamber\tanthropic_side\tnvidia_side\tads_for\tads_against\tmember_key')
    for rank, m in roster(src)[:top]:
        print(f'{rank}\t{m["name"]}\t{m["party"]}-{m["state"]}\t{m["chamber"]}\t{usd(m["a_direct"])}\t{usd(m["n_direct"])}\t'
              f'{usd(counted_ads(src, m["member_key"])[0])}\t{usd(counted_ads(src, m["member_key"])[1])}\t{m["member_key"]}')


def cmd_specs(src):
    members = src.rows('tables/member_money_both_sides.tsv')
    probs, specs = [], []
    for m in members:
        spec, row = member_spec(src, member=m)
        specs.append(spec)
        probs += [f'{m["member_key"]}: {p}' for p in check_sums(spec) + check_words(spec) + check_spec_numbers(spec)]
    return specs, probs


def cmd_sheet(src, top, out, fdir):
    from PIL import Image
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    tiles = []
    for rank, m in roster(src)[:top]:
        spec, _ = member_spec(src, member=m)
        d = out / m['member_key']
        draw(spec, d, fdir)
        (d / 'CARD.json').write_text(spec_json(spec), encoding='utf-8')
        with Image.open(d / 'CARD_430.png') as im:
            tiles.append(im.copy())
    cols = min(5, len(tiles)); rows = (len(tiles) + cols - 1) // cols
    th = max(t.size[1] for t in tiles)
    sheet = Image.new('RGB', (cols * 450 + 20, rows * (th + 20) + 20), STYLE['paper'])
    for i, t in enumerate(tiles):
        sheet.paste(t, (20 + (i % cols) * 450, 20 + (i // cols) * (th + 20)))
    sheet.save(out / 'SHEET.png')
    return out / 'SHEET.png'


def main(argv):
    if not argv:
        print(__doc__); return 2
    cmd, args = argv[0], argv[1:]

    def opt(name, default=None):
        if name in args:
            i = args.index(name)
            if i + 1 >= len(args):
                raise Refusal(f'{name} needs a value')
            return args[i + 1]
        return default
    try:
        fdir = Path(opt('--fonts')) if opt('--fonts') else FONTS_DEFAULT
        if cmd == 'freeze':
            out = freeze(opt('--source') or SOURCE_DEFAULT, opt('--snapshots', str(SNAPSHOTS_DEFAULT)))
            print('frozen:', out)
            print((out / 'SHA256SUMS').read_text(), end='')
            return 0
        if cmd == 'list':
            snap = opt('--snapshot') or newest_snapshot()
            cmd_list(Source(snap, 'snapshot'), int(opt('--top', '533')))
            return 0
        if cmd == 'make':
            who = opt('--member') or opt('--politician')
            out = opt('--out')
            if not who or not out:
                raise Refusal('make needs --member WHO (or --politician WHO) and --out DIR')
            lead = opt('--lead', 'auto')
            if lead != 'auto' and lead not in LEADS:
                raise Refusal(f'--lead {lead}: one of auto, {", ".join(LEADS)}')
            if opt('--panel', 'on') not in ('on', 'off'):
                raise Refusal('--panel on or off')
            spec = make(who, out, opt('--snapshot'), politician='--politician' in args,
                        posts=Path(opt('--posts')) if opt('--posts') else POSTS_DEFAULT, fdir=fdir, lead=lead,
                        panel_on=opt('--panel', 'on') == 'on')
            print(f'card: {Path(out) / "CARD.png"} ({spec["name"]}; leads with {spec.get("lead", "gifts")}: '
                  f'{spec["texts"]["number"]} {"".join(s for s, _ in spec["texts"]["number_label"])})')
            return 0
        if cmd == 'redraw':
            if not args:
                raise Refusal('redraw needs ENTRY_DIR')
            same, old, new = redraw(args[0], opt('--out'), fdir)
            print('redraw: CARD.json', 'EQUAL' if same else 'DIFFERS')
            return 0 if same else 1
        if cmd == 'check':
            if not args:
                raise Refusal('check needs DIR')
            res = check_dir(args[0], fdir, opt('--snapshot'))
            for name, ok, detail in res:
                print(f'{"PASS" if ok else "FAIL"}  {name}: {detail}')
            allok = all(ok for _, ok, _ in res)
            print('card check:', 'PASS' if allok else 'FAIL')
            return 0 if allok else 1
        if cmd == 'specs':
            snap = opt('--snapshot') or newest_snapshot()
            specs, probs = cmd_specs(Source(snap, 'snapshot'))
            print(f'specs computed: {len(specs)}; problems: {len(probs)}')
            for p in probs[:30]:
                print('  ', p)
            return 0 if not probs else 1
        if cmd == 'sheet':
            snap = opt('--snapshot') or newest_snapshot()
            p = cmd_sheet(Source(snap, 'snapshot'), int(opt('--top', '10')), opt('--out'), fdir)
            print('sheet:', p)
            return 0
        raise Refusal(f'unknown command {cmd}')
    except Refusal as ex:
        print('REFUSED:', ex, file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
