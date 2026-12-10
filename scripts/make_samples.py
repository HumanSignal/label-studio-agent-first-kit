"""Generate fictional sample contracts (PDF) for the worked example.

All parties, terms and clauses are invented. The answer key is written to
samples/answer_key.json for checking the Prompt only; it is never sent to it.
"""
import json
import random
from pathlib import Path

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "samples"
OUT.mkdir(exist_ok=True)

random.seed(7)

SUPPLIERS = ["Northwind Analytics Ltd", "Bluefin Logistics Inc", "Cedar Ridge Software LLC",
             "Harbor Point Media Co", "Lumen Fabrication GmbH", "Orchid Data Services Pte Ltd",
             "Granite Peak Consulting LLP", "Silverline Freight Corp", "Maple Grove Labs Inc",
             "Quarry Lane Studios Ltd", "Tidewater Systems Inc", "Juniper Health Partners LLC"]
CUSTOMERS = ["Acme Retail Group", "Fernhill Bank plc", "Kestrel Energy Corp", "Pinecrest University",
             "Vantage Motors Inc", "Brightwater Insurance Ltd"]
KINDS = ["Master Services Agreement", "Software License Agreement", "Supply Agreement",
         "Consulting Agreement", "Distribution Agreement", "Data Processing Agreement"]
LAWS = {
    "England and Wales": "the laws of England and Wales, and the courts of London shall have exclusive jurisdiction",
    "New York": "the laws of the State of New York, without regard to its conflict of laws principles",
    "Delaware": "the laws of the State of Delaware",
    "California": "the laws of the State of California, and venue shall lie in San Francisco County",
    "Other": "the laws of the Province of Ontario and the federal laws of Canada applicable therein",
}


def clause_termination(v):
    if v == "Yes":
        return ("Either party may terminate this Agreement for convenience at any time by giving the other "
                f"party not less than {random.choice([30, 60, 90])} days' prior written notice.")
    if v == "No":
        return ("This Agreement may be terminated only for material breach that remains uncured thirty (30) days "
                "after written notice. Neither party may terminate this Agreement for convenience.")
    return "Either party may terminate this Agreement upon the other party's material uncured breach."


def clause_cap(v):
    if v == "Yes":
        return ("Except for breaches of confidentiality, each party's aggregate liability arising out of this "
                "Agreement shall not exceed the fees paid in the twelve (12) months preceding the claim.")
    if v == "No":
        return ("Nothing in this Agreement limits either party's liability, and each party shall be liable for "
                "all damages caused by its breach.")
    return "Each party shall indemnify the other against third-party claims arising from its gross negligence."


def clause_noncompete(v):
    if v == "Yes":
        return ("During the Term and for twelve (12) months thereafter, Supplier shall not provide substantially "
                "similar services to any direct competitor of Customer in the Territory.")
    if v == "No":
        return ("Nothing in this Agreement restricts either party from doing business with any third party, "
                "including competitors of the other party.")
    return "Each party shall keep the other party's pricing confidential."


def build(i):
    supplier = SUPPLIERS[i]
    customer = random.choice(CUSTOMERS)
    kind = random.choice(KINDS)
    law = random.choice(list(LAWS))
    term = random.choice(["Yes", "No", "Not stated"])
    cap = random.choice(["Yes", "No", "Not stated"])
    nc = random.choice(["Yes", "No", "Not stated"])
    year = random.choice([2023, 2024, 2025])
    eff = f"{year}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
    years = random.choice([1, 2, 3])
    exp = f"{year + years}{eff[4:]}"
    renewal = random.choice([
        ("automatically renews for successive one (1) year periods unless either party gives sixty (60) days' "
         "notice of non-renewal", "Automatic 1-year renewals unless 60 days' notice"),
        ("may be renewed for one additional two (2) year term by mutual written agreement",
         "One 2-year renewal by mutual agreement"),
        ("shall not renew", "No renewal"),
    ])
    styles = getSampleStyleSheet()
    body = ParagraphStyle("b", parent=styles["BodyText"], fontSize=10.5, leading=15, spaceAfter=8)
    h = ParagraphStyle("h", parent=styles["Heading3"], spaceBefore=10)
    story = [
        Paragraph(kind.upper(), styles["Title"]),
        Paragraph(f"This {kind} (the \"Agreement\") is entered into as of {eff} (the \"Effective Date\") between "
                  f"<b>{supplier}</b> (\"Supplier\") and <b>{customer}</b> (\"Customer\").", body),
        Paragraph("1. Services", h),
        Paragraph("Supplier shall provide the services described in each Statement of Work executed under this "
                  "Agreement, in a professional manner consistent with industry standards.", body),
        Paragraph("2. Fees and Payment", h),
        Paragraph("Customer shall pay all undisputed invoices within thirty (30) days of receipt. Late amounts "
                  "accrue interest at one percent (1%) per month.", body),
        Paragraph("3. Term and Renewal", h),
        Paragraph(f"This Agreement commences on the Effective Date and expires on {exp}, and thereafter "
                  f"{renewal[0]}.", body),
        Paragraph("4. Termination", h),
        Paragraph(clause_termination(term), body),
        Paragraph("5. Confidentiality", h),
        Paragraph("Each party shall protect the other's Confidential Information with at least reasonable care "
                  "and use it only to perform this Agreement.", body),
        Paragraph("6. Limitation of Liability", h),
        Paragraph(clause_cap(cap), body),
        Paragraph("7. Restrictive Covenants", h),
        Paragraph(clause_noncompete(nc), body),
        Paragraph("8. Governing Law", h),
        Paragraph(f"This Agreement shall be governed by and construed in accordance with {LAWS[law]}.", body),
        Spacer(1, 18),
        Paragraph(f"Signed for {supplier}: ____________________ &nbsp;&nbsp; Signed for {customer}: "
                  "____________________", body),
        Spacer(1, 6),
        Paragraph("<i>Fictional sample contract generated for a product walkthrough.</i>", body),
    ]
    slug = supplier.split()[0].lower()
    name = f"{i + 1:02d}_{slug}_{kind.split()[0].lower()}.pdf"
    SimpleDocTemplate(str(OUT / name), pagesize=LETTER, title=f"{kind} - {supplier}",
                      leftMargin=72, rightMargin=72, topMargin=72, bottomMargin=72).build(story)
    return name, {"governingLaw": law, "terminationForConvenience": term, "capOnLiability": cap,
                  "nonCompete": nc, "expirationDate": exp, "renewalTerm": renewal[1]}


key = dict(build(i) for i in range(len(SUPPLIERS)))
(ROOT / "samples" / "answer_key.json").write_text(json.dumps(key, indent=2))
print(f"wrote {len(key)} PDFs to {OUT}")
