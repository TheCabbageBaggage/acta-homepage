#!/usr/bin/env python3
"""Baut die statischen Seiten von actasystems.eu.

Inhalte:  src/pages/<name>.html  (nur der Inhalt von <main>)
Rahmen:   src/layout.html        (Kopf, Navigation, Fuß)
Stil:     assets/site.css

Aufruf:   python3 src/build.py      → schreibt <name>.html ins Repo-Wurzelverzeichnis

Platzhalter in Seiten: {{SHOP}} (Webshop-Adresse), {{LOGO}} (Logo als SVG),
{{PART:name}} (fügt src/partials/name.svg oder name.html ein).
"acta.systems" im sichtbaren Text wird automatisch zweifarbig gesetzt.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
SHOP = "https://shop.actasystems.eu"
BASE = "https://actasystems.eu"

# Datei, Seitentitel, Beschreibung, aktiver Menüpunkt
PAGES = [
    ("index", "acta.systems – Software, gebaut und betrieben mit KI-Agenten",
     "acta.systems entwickelt Oma, Gym, Kraftkost, Clipper und Lotse mit KI-Agenten und wertet technische Dokumente für Industriebetriebe aus.", ""),
    ("leistungen", "Leistungen und Preise – acta.systems",
     "Sieben Pakete mit festem Umfang, fester Lieferzeit und Festpreis: Dokumenten-Check, Sicherheitscheck, Pipeline- und Wissensassistent-Pilot, Betrieb.", "leistungen"),
    ("beispiele", "Beispiele – acta.systems",
     "Drei Beispiele aus der Praxis: Prüfberichte auswerten, Schriftfelder aus technischen Zeichnungen lesen, Fristen aus Dokumenten erkennen und erinnern.", "leistungen"),
    ("beispiel-pruefberichte", "Beispiel: Prüfberichte automatisch auswerten – acta.systems",
     "Wie aus gescannten Prüfberichten ein Datensatz mit Quellenangabe für das ERP wird, und was dabei nicht automatisch passiert.", "leistungen"),
    ("beispiel-zeichnungen", "Beispiel: Daten aus technischen Zeichnungen – acta.systems",
     "Schriftfeld, Werkstoff, Revision und Toleranzangaben aus technischen Zeichnungen lesen und Revisionsstände vergleichen.", "leistungen"),
    ("beispiel-fristen", "Beispiel: Fristen erkennen und erinnern – acta.systems",
     "Prüf-, Kalibrier- und Kündigungsfristen aus Bescheinigungen und Verträgen lesen und rechtzeitig daran erinnern.", "leistungen"),
    ("vorgehen", "Vorgehen – acta.systems",
     "Vom Erstgespräch über Check und Pilot bis zum Betrieb: Ablauf, Abnahme, Datenschutz und Sicherheit.", "leistungen"),
    ("ueber-uns", "Über uns – acta.systems",
     "Wer hinter acta.systems steht und wie wir arbeiten.", "ueber-uns"),
    ("faq", "Häufige Fragen – acta.systems",
     "Antworten zu Daten, Ablauf, Preisen, Abnahme und Technik.", "leistungen"),
    ("kontakt", "Kontakt – acta.systems",
     "Erstgespräch vereinbaren oder eine Frage stellen.", "kontakt"),
    ("impressum", "Impressum – acta.systems", "Impressum und Offenlegung.", ""),
    ("datenschutz", "Datenschutz – acta.systems", "Datenschutzinformation für diese Website.", ""),
]

NAV = [("index#produkte", "Produkte"), ("index#arbeitsweise", "Arbeitsweise"), ("leistungen", "Für Industrie"),
       ("ueber-uns", "Über uns"), ("kontakt", "Kontakt")]

# ---------- Englisch (Ausgabe unter /en/) ----------
# Quell-Schlüssel (deutsch) → englischer Dateiname. Links in src/pages-en/ verwenden die deutschen
# Schlüssel wie in src/pages/; build.py schreibt sie für /en/ auf die englischen Namen um.
EN_NAMES = {"index": "index", "leistungen": "services", "beispiele": "examples",
            "beispiel-pruefberichte": "example-inspection-reports", "beispiel-zeichnungen": "example-drawings",
            "beispiel-fristen": "example-deadlines", "vorgehen": "process", "ueber-uns": "about",
            "faq": "faq", "kontakt": "contact", "impressum": "imprint", "datenschutz": "privacy"}
EN_META = {
    "index": ("acta.systems – software built and run with AI agents",
              "acta.systems develops Oma, Gym, Kraftkost, Clipper and Lotse with AI agents and extracts data from technical documents for industrial companies."),
    "leistungen": ("Services and prices – acta.systems",
                   "Seven packages with fixed scope, fixed delivery time and fixed price: document check, security check, pipeline and knowledge assistant pilots, operation."),
    "beispiele": ("Examples – acta.systems",
                  "Three examples: reading inspection reports, title blocks of technical drawings, and deadlines in certificates and contracts."),
    "beispiel-pruefberichte": ("Example: extracting inspection reports – acta.systems",
                               "How scanned inspection reports become a record with source references for your ERP, and what is not automated."),
    "beispiel-zeichnungen": ("Example: data from technical drawings – acta.systems",
                             "Reading title block, material, revision and tolerances from technical drawings and comparing revisions."),
    "beispiel-fristen": ("Example: finding deadlines and sending reminders – acta.systems",
                         "Reading inspection, calibration and notice periods from certificates and contracts and reminding the right person in time."),
    "vorgehen": ("Process – acta.systems", "From the first call through check and pilot to operation: steps, acceptance, data protection and security."),
    "ueber-uns": ("About – acta.systems", "Who is behind acta.systems and how we work."),
    "faq": ("FAQ – acta.systems", "Answers on data, process, prices, acceptance and technology."),
    "kontakt": ("Contact – acta.systems", "Book an intro call or ask a question."),
    "impressum": ("Imprint – acta.systems", "Legal notice and disclosure."),
    "datenschutz": ("Privacy – acta.systems", "Privacy information for this website."),
}
NAV_EN = [("index#produkte", "Products"), ("index#arbeitsweise", "How we work"), ("leistungen", "For industry"),
          ("ueber-uns", "About"), ("kontakt", "Contact")]


def nav_html(active, nav=None, names=None):
    nav = nav or NAV
    names = names or {k: k for k, _ in NAV + [("index", "")]}
    def link(k):
        page, _, anchor = k.partition("#")
        return f"{names.get(page, page)}.html" + (f"#{anchor}" if anchor else "")
    return "".join(
        f'<a href="{link(k)}"{" aria-current=\"page\"" if k == active else ""}>{t}</a>' for k, t in nav)


def brand_words(html):
    head, body = html.split("<body>", 1)
    def wrap(seg):
        return re.sub(r"acta\.systems\b", '<span class="bw">acta.<span class="bw-s">systems</span></span>', seg)
    body = re.sub(r">([^<]+)<", lambda m: ">" + wrap(m.group(1)) + "<", body)
    return head + "<body>" + body


def page_url(lang, name):
    if lang == "de":
        return BASE + ("/" if name == "index" else f"/{name}.html")
    en = EN_NAMES[name]
    return BASE + ("/en/" if en == "index" else f"/en/{en}.html")


def render(lang, name, title, desc, active):
    en = lang == "en"
    layout = (SRC / ("layout-en.html" if en else "layout.html")).read_text(encoding="utf-8")
    logo = (SRC / "logo.svg").read_text(encoding="utf-8")
    body = (SRC / ("pages-en" if en else "pages") / f"{name}.html").read_text(encoding="utf-8")
    def part(m):
        # Skizzen gibt es als .svg oder .html, englische Fassungen haben Vorrang
        dirs = (["partials-en"] if en else []) + ["partials"]
        for d in dirs:
            for ext in ("svg", "html"):
                f = SRC / d / f"{m.group(1)}.{ext}"
                if f.exists():
                    return f.read_text(encoding="utf-8").strip()
        raise FileNotFoundError(m.group(1))
    body = re.sub(r"\{\{PART:([\w-]+)\}\}", part, body)
    html = (layout.replace("{{TITLE}}", title).replace("{{DESC}}", desc).replace("{{URL}}", page_url(lang, name))
            .replace("{{URL_DE}}", page_url("de", name)).replace("{{URL_EN}}", page_url("en", name))
            .replace("{{NAV}}", nav_html(active, NAV_EN if en else NAV, EN_NAMES if en else None))
            .replace("{{BODY}}", body))
    # Sprachumschalter: relativer Link zur Gegenseite
    if en:
        alt = "../" + ("index.html" if name == "index" else f"{name}.html")
    else:
        alt = "en/" + EN_NAMES[name] + ".html"
    html = html.replace("{{LANGLINK}}", alt)
    html = brand_words(html)
    html = html.replace("{{LOGO}}", logo).replace("{{SHOP}}", SHOP)
    if en:
        # interne Links auf englische Dateinamen, Assets eine Ebene höher
        html = re.sub(r'href="([\w-]+)\.html(#[\w-]*)?"',
                      lambda m: f'href="{EN_NAMES.get(m.group(1), m.group(1))}.html{m.group(2) or ""}"', html)
        html = html.replace('href="assets/', 'href="../assets/').replace('src="assets/', 'src="../assets/')
        html = html.replace('href="../../', 'href="../')
    assert "{{" not in html, f"offener Platzhalter in {lang}/{name}"
    out = ROOT / ("en" if en else "") / f"{EN_NAMES[name] if en else name}.html"
    out.parent.mkdir(exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{lang}/{out.name}  {len(html)//1024} KB")


def build():
    for name, title, desc, active in PAGES:
        render("de", name, title, desc, active)
    if (SRC / "pages-en").exists():
        for name, _, _, active in PAGES:
            if (SRC / "pages-en" / f"{name}.html").exists():
                t, d = EN_META[name]
                render("en", name, t, d, active)


if __name__ == "__main__":
    build()
