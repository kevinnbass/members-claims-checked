"""Recount television orders and the matching invoice on separate bases."""
import csv
from datetime import date
from decimal import Decimal
from hashlib import sha256
from io import BytesIO, StringIO
import json
import re

from PIL import Image

import order_art
import source_panel


FIELDS = "record_id buy_id role station index_station product_as_printed advertiser_as_printed agency_as_printed order_no alt_order estimate original_date revision_date print_date index_date flight_first flight_last invoice_no invoice_date invoice_first invoice_last spots gross_usd net_usd ordered_counted_usd invoiced_counted_usd agency_commission_usd public_url pdf_sha256 pdf_page locator index_folder index_link_line pf1_doc_line pf1_buy_line decision".split()
SOURCE_FIELDS = "source_id kind public_url sha256 locator".split()
SENTENCE = "Anthropic announced $20 million for Public First Action on Feb. 12, 2026, and another $20 million on July 21."
WFFT_PDF = "16d8487f088d0f163648c0e34c59c29520da1dfe0372c99e8cb59e3297855a89"


def require(ok, label):
    if not ok:
        raise ValueError(label)


def cents(value):
    require(isinstance(value, str) and re.fullmatch(r"(?:0|[1-9]\d*)\.\d\d", value), "USD field must show cents")
    return int(Decimal(value)*100)


def display(c):
    return f"${c//100:,}" if c%100 == 0 else f"${c//100:,}.{c%100:02d}"


def column(rows, key):
    require(len(set(r[key] for r in rows))==len(rows) and all(r[key] for r in rows), "empty or duplicate "+key)


def recount(view):
    """Use the signed decisions on issued versions. Check against gross amounts."""
    require(view["bioguide"]=="B001299" and view["name"]=="U.S. Senator Jim Banks", "wrong subject")
    require(view["layout"]=={"funding":SENTENCE}, "announcement wording")
    crop = view["crop"]
    require(crop["pdf_sha256"]==WFFT_PDF and crop["page"]==1 and crop["dpi"]==1440 and
            crop["origin"]=="top left" and crop["rectangle_pt"]==list(source_panel.CROP_PT) and
            crop["label_pt"]==list(source_panel.LABEL_PT), "source selection")
    docs, sources = view["records"], view["sources"]
    require(docs and all(set(r)==set(FIELDS) for r in docs), "document columns")
    require(sources and all(set(r)==set(SOURCE_FIELDS) for r in sources), "source columns")
    column(docs,"record_id")
    column(sources,"source_id")
    require(len(sources)==20 and len(docs)==11,"document inventory")
    proofs = {s["source_id"]:(s["sha256"],s["public_url"],s["kind"]) for s in sources}
    for key, digest in (("AR0004","4c611de4bd5f6c8cba23ace46eba448109e94c101ab1393f0d32e59e784d2659"),
                        ("AR0006","88e9cdb2d382ca153c24681cdb345d4876b65adfaf14622a4a673550c0ec5cb9")):
        require(key in proofs and proofs[key][0]==digest and proofs[key][2]=="announcement",
                "announcement source")
    require({s["source_id"] for s in sources if s["kind"] in ("order","invoice")}==
            {r["record_id"] for r in docs},"station files")
    column(docs,"pdf_sha256")
    orders, invoices, excluded = {}, [], []
    for r in docs:
        require(proofs.get(r["record_id"]) == (r["pdf_sha256"],r["public_url"],"invoice" if r["invoice_no"] else "order")
                and r["public_url"]=="https://files.fcc.gov/download/"+r["record_id"]+".pdf"
                and r["pdf_page"] and r["locator"],"missing PDF citation")
        ordered = cents(r["ordered_counted_usd"])
        invoiced = cents(r["invoiced_counted_usd"])
        require(not (ordered and invoiced), "one row has both measures")
        require(r["estimate"]=="9723" and r["product_as_printed"].split()[:1]==["IN-Banks"], "label or estimate")
        require(r["buy_id"]==r["station"]+"-"+r["order_no"], "buy identity")
        require(r["role"] in {"earlier_order","parallel_filing","latest_order","linked_invoice"},
                "unknown document role")
        require(bool(ordered)==(r["role"]=="latest_order") and bool(invoiced)==(r["role"]=="linked_invoice"),
                "counted column contradicts the role")
        require(cents(r["gross_usd"])==cents(r["net_usd"])+cents(r["agency_commission_usd"]), "commission split")
        if not (ordered or invoiced):
            excluded.append(r)
            continue
        require(cents(r["gross_usd"]) == (ordered or invoiced), "counted amount differs from gross")
        label = r["station"]
        if invoiced:
            require(r["invoice_no"] and label == "WFFT", "unmatched invoice")
            invoices.append(r)
            continue
        require(label and label not in orders and not r["invoice_no"] and r["order_no"], "duplicate or incomplete order")
        require(r["product_as_printed"].endswith(" "+label), "product label differs")
        require("public first action" in r["advertiser_as_printed"].lower(), "advertiser spelling")
        orders[label]=r
    require(set(orders)=={"WTHR","WXIN","WPTA","WTTV","EPTA","WFFT"}, "six order labels")
    column(list(orders.values()),"buy_id")
    require(len(invoices)==1 and invoices[0]["buy_id"]==orders["WFFT"]["buy_id"], "invoice must match the WFFT buy")
    require(orders["WFFT"]["pdf_sha256"]==WFFT_PDF and orders["WFFT"]["order_no"]=="4577504", "source order identity")
    column(list(orders.values()),"order_no")
    column(list(orders.values()),"alt_order")
    for key,r in orders.items():
        expected = ("POL/Public First Action PAC" if key in ("WXIN","WTTV") else
                    "ISS/ Public First Action" if key=="WTHR" else "Public First Action")
        require(r["advertiser_as_printed"]==expected, "advertiser spelling")
        require(r["agency_as_printed"]=="Total Video Placements"+(" / POL" if key=="WTHR" else ""),
                "agency spelling")
    require(orders["EPTA"]["index_station"]==orders["WPTA"]["index_station"]=="WPTA", "EPTA filing")
    idx = sorted((r["station"],r["role"],r["index_station"]) for r in excluded)
    require(idx==[("WTHR","earlier_order","WTHR"),("WTHR","earlier_order","WTHR"),
                  ("WTTV","parallel_filing","WTTK"),("WXIN","earlier_order","WXIN")], "versions")
    for r in excluded+[invoices[0]]:
        parent = orders[r["station"]]
        for field in ("buy_id","order_no","alt_order","estimate","flight_first","flight_last",
                      "advertiser_as_printed","agency_as_printed"):
            require(r[field]==parent[field], "unlinked "+field)
        if r["station"]!="WXIN":
            for field in ("gross_usd","net_usd","agency_commission_usd","spots"):
                require(r[field]==parent[field], "buy amount or spot count differs")
        if r["role"]=="earlier_order":
            require(r["revision_date"] < parent["revision_date"], "order version")
        if r["role"]=="parallel_filing":
            require(r["product_as_printed"]==parent["product_as_printed"] and
                    r["revision_date"]==parent["revision_date"], "different simultaneous filing")
    inv = invoices[0]
    require([inv[k] for k in ("invoice_no","invoice_date","invoice_first","invoice_last",
            "index_date","flight_first","flight_last","agency_commission_usd","net_usd")] ==
            ["4577504-1","2026-10-25","2026-09-28","2026-10-25","2026-10-27","2026-10-07",
             "2026-10-27","1417.50","8032.50"],"invoice dates and breakdown")
    spans = [(date.fromisoformat(r["flight_first"]),date.fromisoformat(r["flight_last"])) for r in orders.values()]
    require(all(a<=b for a,b in spans), "reversed scheduled dates")
    require([min(a for a,b in spans).isoformat(),max(b for a,b in spans).isoformat()]==view["scheduled_dates"]
            ==["2026-09-30","2026-10-27"], "scheduled date range")
    amounts={k:cents(r["ordered_counted_usd"]) for k,r in orders.items()}
    old = [r for r in excluded if r["station"]=="WXIN" and cents(r["gross_usd"])==7472500]
    require(old and all(r["buy_id"]==orders["WXIN"]["buy_id"] for r in old)
            and cents(old[0]["gross_usd"])-amounts["WXIN"]==62500, "superseded WXIN order or credit")
    require(int(old[0]["spots"])-int(orders["WXIN"]["spots"])==1 and
            orders["WXIN"]["print_date"]=="2026-10-30", "WXIN spot credit")
    total = sum(amounts.values())
    invoice = cents(invoices[0]["invoiced_counted_usd"])
    require(total==25148500 and invoice==amounts["WFFT"]==945000, "separate order or invoice totals")
    ordered = sorted(amounts,key=lambda k:-amounts[k])
    return orders, ordered, invoices[0], total, invoice


def data_tsv(keys, records):
    out=StringIO(newline="")
    writer=csv.DictWriter(out,fieldnames=keys,delimiter="\t",lineterminator="\n")
    writer.writeheader()
    writer.writerows(records)
    return out.getvalue().encode("utf-8")


def encoded(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+"\n").encode("utf-8")


def image_bytes(image):
    out=BytesIO()
    image.save(out,format="PNG")
    return out.getvalue()


def draw(view, fonts, crop):
    spec = layout(view)
    require(sha256(crop).hexdigest()==view["crop"]["png_sha256"],"source crop differs")
    with Image.open(BytesIO(crop)) as im:
        panel = source_panel.panel(im,fonts,"WFFT order 4577504", "Product label enlarged")
    image, boxes=order_art.render(spec,fonts,panel)
    return image_bytes(image),spec,boxes

def layout(view):
    orders, labels, invoice_record, total, invoice = recount(view)
    return dict(
        kicker="U.S. Senator Jim Banks   /   Indiana   /   2026",
        name="TV time labeled IN-Banks",
        label="Six orders · Gross amounts include commissions",
        amount=display(total),
        funding=view["layout"]["funding"],
        dates="Scheduled Sept. 30 to Oct. 27, 2026",
        rows=[dict(label=k, value=display(cents(orders[k]["ordered_counted_usd"]))) for k in labels],
        invoice=f"{display(invoice)} invoiced on file · WFFT only, included above",
        crop_label="WXIN and WTTV list POL/Public First Action PAC. WTHR lists ISS/ Public First Action. The other three list Public First Action.",
        restriction="Anthropic says both donations were for public education and policy only and could not be used to influence any candidate’s election.",
        tracing="Neither announcement links funds to these orders. The files do not establish a common legal payer or a position on Banks.",
        source="FCC station files through Dec. 19, 2026 · Anthropic announcements"
    )


def recount_table(view):
    orders, labels, inv, total, invoice = recount(view)
    columns = ["measure","station","order_no","invoice_no","amount_usd","record_id","pdf_page","public_url"]
    rows = []
    for r in [orders[k] for k in labels]+[inv]:
        order = r["role"]=="latest_order"
        row = {k:r[k] for k in columns if k in r}
        row["measure"]="gross_order" if order else "matching_gross_invoice"
        row["amount_usd"]=r["ordered_counted_usd" if order else "invoiced_counted_usd"]
        rows.append(row)
    require(sum(cents(r["amount_usd"]) for r in rows if r["measure"]=="gross_order")==total
            and cents(rows[-1]["amount_usd"])==invoice, "measure reconciliation")
    return data_tsv(columns,rows)


def finding(total):
    """The title: what was found, with its size."""
    return f"Six Indiana TV orders labeled IN-Banks come to {display(total)} gross, all naming Public First Action as the advertiser"


def page_head(view, citations, invoice):
    """What stands between the first paragraph and the account: the money the card names, the tables, the sources, the check, the limits, the maker."""
    return "\n".join([
        view["layout"]["funding"] + " Anthropic says both donations were for public education and policy only and could not be used to influence any candidate’s election.", "",
        "- **The tables behind the card:** [the six orders and the one invoice](RECOUNT.tsv), [every record read, counted or not](TV_RECORDS.tsv).",
        f"- **The sources:** the stations’ public files at the FCC. Every order is linked in the table below. Anthropic’s announcements of [Feb. 12]({citations['AR0004']['public_url']}) "
        f"and [July 21, 2026]({citations['AR0006']['public_url']}). [SOURCES.tsv](SOURCES.tsv) has the hashes.",
        "- **How to check it and draw it again:** in this folder run `python3 -IB redraw.py --out ../redrawn` (Python 3 with Pillow). "
        "It checks every file, counts again, draws the card and compares it.",
        f"- **What it does not show:** that a donation of Anthropic’s paid for this: none is traced. That the orders were aired or paid: an order can change or be cancelled, "
        f"and one matching invoice was found, for {display(invoice)}. Who is the legal payer. What the ads said, or a position on Banks.",
        "- **Who made it:** scripts and AI models. Not checked by a person."])


def notes(view):
    orders, labels, inv, total, invoice = recount(view)
    bullet = []
    for k in labels:
        r=orders[k]
        row = [k,display(cents(r["ordered_counted_usd"])),r["advertiser_as_printed"],
               r["product_as_printed"],"["+r["order_no"]+"]("+r["public_url"]+")"]
        bullet.append("| " + " | ".join(row) + " |")
    table = "\n".join(bullet)
    citations = {r["source_id"]:r for r in view["sources"]}
    earlier = next(r for r in view["records"] if r["station"]=="WXIN" and r["role"]=="earlier_order")
    context = (f"Six Indiana TV orders carried the label IN-Banks. The latest gross amounts totaled {display(total)}, "
               "including agency commissions. The scheduled dates span Sept. 30 to Oct. 27, 2026. "
               f"The only matching invoice in these files was for {display(invoice)} at WFFT. "
               "That order is already in the total.")
    names = ("Public First Action appears in all six advertiser fields. "
             "The label groups the orders. It does not establish a common legal payer, a position on Jim Banks "
             "or what the ads said.")
    limit = ("Anthropic said in July that both donations were restricted to public education and policy and could "
             "not be used to influence the election of any candidate. Neither announcement traces a donation to these orders.")
    caption = "\n\n".join((context,names,view["layout"]["funding"],limit)) + "\n"
    readme = f"""# {finding(total)}

![The card: {finding(total)}](CARD.png)

{context}

{page_head(view, citations, invoice)}

## What the station files say

{names} The name in the heading refers to U.S. Senator Jim Banks of Indiana (B001299). The link to him is the printed label alone. The records do not show that Banks asked for these orders or received money from them. An order can change or be cancelled.

| Printed station | Gross ordered | Advertiser as printed | Product as printed | FCC order |
| --- | ---: | --- | --- | --- |
{table}

The orders share estimate 9723 and overlapping flight dates. The WTHR agency field reads “Total Video Placements / POL”. The other five read “Total Video Placements”. The Capitol Hill Access index places the WXIN and WTTV orders under Public First Action and WTHR under ISS Public First Action. The advertiser variants do not establish that a committee called Public First PAC placed any of the orders.

## Count each order once

The eleven station documents contain six latest orders, three earlier versions, a parallel filing and a matching invoice. PF1 refers to the dated TV records in the linked study tables. Sum ordered_counted_usd in TV_RECORDS.tsv. Read invoiced_counted_usd separately. RECOUNT.tsv lists the six orders and one invoice on separate measures. Gross amounts include the agency commission. Blank fields stand for unavailable or inapplicable information.

- WXIN’s [earlier order]({earlier['public_url']}) listed $74,725 for 42 spots. The [version printed Oct. 30]({orders['WXIN']['public_url']}) credited one $625 spot and lists $74,100 for 41. Its printed original date belongs to the replacement.
- The three WTHR versions carry the same $79,550. The product coding changed. The Oct. 21 revision counts once.
- EPTA is printed on order 4577446 in the WPTA file. WPTA order 4577465 is a different contract.
- WTTV and WTTK have different PDF files for one contract, 5419864, with identical order text and alternate order 25020667. The amount counts once.
- Other Indiana orders labeled IN-04 with estimate 9227 are outside this count.

## The one matching invoice

The [WFFT invoice]({inv['public_url']}) is 4577504-1 for [order 4577504]({orders['WFFT']['public_url']}). The alternate order is WOC15911370. The scheduled WFFT flight was Oct. 7–27. The invoice period was Sept. 28–Oct. 25. Its date was Oct. 25 and its index date was Oct. 27. The invoice shows {display(invoice)} gross, $1,417.50 agency commission and $8,032.50 net due. The remaining five orders total {display(total-invoice)} gross. The absence of matching invoices for those five in the files checked through Dec. 19 does not establish what eventually happened.

The invoice lists three spot times on Oct. 11 and 25, including an Oct. 25 replacement for Oct. 18. The reported balance was $0.00 on Oct. 27. These entries alone do not identify a payment or establish the content of any ad. The total above measures ordered time.

## Funding context

{view['layout']['funding']}

{limit}

The [Feb. 12 announcement]({citations['AR0004']['public_url']}) gives the first amount. The [July 21 announcement]({citations['AR0006']['public_url']}) gives the second and states the restriction on both. The dates refer to the announcements.

## Check the records and redraw

TV_RECORDS.tsv includes the FCC document identifiers, PDF hashes, public links, dates and page locators. SOURCES.tsv identifies the order files, the Dec. 19 index, the dated study tables and the two announcements. PDF line references use the pdftotext layout option. The underlying records keep order, revision, printing, filing, schedule and invoice dates separate.

SOURCE_CROP.png comes from page 1 of the WFFT order. Coordinates are points from the upper left of the 612 by 792 point page. The source rectangle runs from (82, 68) to (230, 158). The left view ends below Estimate. The outlined area is enlarged on the right and the printed IN-Banks label at (171, 116) to (205, 126) is underlined. The marks preserve the printed ink.

The WFFT PDF SHA256 is {WFFT_PDF}. With that PDF saved locally as order.pdf, the source crop can be reproduced in a new directory using Poppler.

    pdftoppm -f 1 -l 1 -singlefile -r 1440 -x 1640 -y 1360 -W 2960 -H 1800 -png order.pdf SOURCE_CROP

The included crop and fonts suffice to redraw the figure offline. Python 3 and Pillow with RAQM, variable font and WOFF2 support are required. From this entry use a fresh output directory outside it.

    python3 -IB redraw.py --out ../redrawn

The script checks SHA256SUMS, recounts the two measures and compares the labels, geometry, tables and picture bytes before writing. Different font or rendering libraries may produce different pixels and stop the comparison.
"""
    return readme.encode("utf-8"),caption.encode("utf-8")


def files(view, fonts, crop):
    png,spec,boxes = draw(view, fonts, crop)
    readme,caption = notes(view)
    return {"CARD.png":png,"CARD.json":encoded(spec),"ARTWORK.json":encoded(boxes),
            "TV_RECORDS.tsv":data_tsv(FIELDS,view["records"]),
            "SOURCES.tsv":data_tsv(SOURCE_FIELDS,view["sources"]),
            "RECOUNT.tsv":recount_table(view),"README.md":readme,"CAPTION_FACTS.txt":caption}
