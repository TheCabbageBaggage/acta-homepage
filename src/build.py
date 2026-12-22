#!/usr/bin/env python3
"""Baut die statischen Seiten von actasystems.eu.

Inhalte:  src/pages/<name>.html  (nur der Inhalt von <main>)
Rahmen:   src/layout.html        (Kopf, Navigation, Fuß)
Stil:     assets/site.css

Aufruf:   python3 src/build.py      → schreibt <name>.html ins Repo-Wurzelverzeichnis

Platzhalter in Seiten: {{LOGO}} (Logo als SVG),
{{PART:name}} (fügt src/partials/name.svg oder name.html ein).
"acta.systems" im sichtbaren Text wird automatisch zweifarbig gesetzt.
"""
import pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE = "https://actasystems.eu"

# Datei, Seitentitel, Beschreibung, aktiver Menüpunkt
PAGES = [
    ("index", "acta.systems – Software, gebaut und betrieben mit KI-Agenten",
     "acta.systems entwickelt Oma, Gym, Kraftkost, Clipper und Lotse mit KI-Agenten. Dazu Demos für die Industrie.", ""),
    ("beispiele", "Automatisierungs-Use-Cases für die Industrie – acta.systems",
     "Drei Demos mit erfundenen Daten: Berichte lesen, Zeichnungen verstehen, Termine im Blick behalten.", ""),
    ("beispiel-pruefberichte", "Demo: Berichte lesen – acta.systems",
     "Wie ein Agent Werte aus Berichten liest und Unsicheres markiert.", ""),
    ("beispiel-zeichnungen", "Demo: Zeichnungen verstehen – acta.systems",
     "Wie ein Agent Angaben aus Zeichnungen liest und Versionen vergleicht.", ""),
    ("beispiel-fristen", "Demo: Termine im Blick behalten – acta.systems",
     "Wie ein Agent Fristen in Dokumenten erkennt und daran erinnert.", ""),
    ("ueber-uns", "Über uns – acta.systems",
     "Woher die Produkte von acta.systems kommen und wie mit KI-Agenten gearbeitet wird.", "ueber-uns"),
    ("kontakt", "Kontakt – acta.systems",
     "Fragen und Hinweise an acta.systems.", "kontakt"),
    ("impressum", "Impressum – acta.systems", "Impressum und Offenlegung.", ""),
    ("datenschutz", "Datenschutz – acta.systems", "Datenschutzinformation für diese Website.", ""),
]

NAV = [("index#produkte", "Produkte"), ("index#arbeitsweise", "Arbeitsweise"), ("index#industrie", "Industrie"),
       ("ueber-uns", "Über uns"), ("kontakt", "Kontakt")]

# ---------- Englisch (Ausgabe unter /en/) ----------
# Quell-Schlüssel (deutsch) → englischer Dateiname. Links in src/pages-en/ verwenden die deutschen
# Schlüssel wie in src/pages/; build.py schreibt sie für /en/ auf die englischen Namen um.
EN_NAMES = {"index": "index", "beispiele": "examples",
            "beispiel-pruefberichte": "example-inspection-reports", "beispiel-zeichnungen": "example-drawings",
            "beispiel-fristen": "example-deadlines", "ueber-uns": "about",
            "kontakt": "contact", "impressum": "imprint", "datenschutz": "privacy"}
EN_META = {
    "index": ("acta.systems – software built and run with AI agents",
              "acta.systems develops Oma, Gym, Kraftkost, Clipper and Lotse with AI agents. Plus demos for industry."),
    "beispiele": ("Automation use cases for industry – acta.systems",
     "Three demos with invented data: reading reports, understanding drawings, keeping track of dates."),
    "beispiel-pruefberichte": ("Demo: reading reports – acta.systems",
     "How an agent reads values from reports and flags uncertain ones."),
    "beispiel-zeichnungen": ("Demo: understanding drawings – acta.systems",
     "How an agent reads details from drawings and compares versions."),
    "beispiel-fristen": ("Demo: keeping track of dates – acta.systems",
     "How an agent spots deadlines in documents and sends reminders."),
    "ueber-uns": ("About – acta.systems",
     "Where the products come from and how the work with AI agents is done."),
    "kontakt": ("Contact – acta.systems",
     "Questions and comments for acta.systems."),
    "impressum": ("Imprint – acta.systems", "Legal notice and disclosure."),
    "datenschutz": ("Privacy – acta.systems", "Privacy information for this website."),
}
NAV_EN = [("index#produkte", "Products"), ("index#arbeitsweise", "How we work"), ("index#industrie", "Industry"),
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
    html = html.replace("{{LOGO}}", logo)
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
