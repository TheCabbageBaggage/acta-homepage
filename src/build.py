#!/usr/bin/env python3
"""Baut die statischen Seiten von actasystems.eu.

Inhalte:  src/pages/<name>.html  (nur der Inhalt von <main>)
Rahmen:   src/layout.html        (Kopf, Navigation, Fuß)
Stil:     assets/site.css

Aufruf:   python3 src/build.py      → schreibt <name>.html, sitemap.xml, robots.txt und llms.txt ins Repo-Wurzelverzeichnis

Platzhalter in Seiten: {{LOGO}} (Logo als SVG),
{{PART:name}} (fügt src/partials/name.svg oder name.html ein).
"acta.systems" im sichtbaren Text wird automatisch zweifarbig gesetzt.
"""
import json, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
BASE = "https://actasystems.eu"

# Datei, Seitentitel, Beschreibung, aktiver Menüpunkt
PAGES = [
    ("index", "acta.systems – Software, gebaut und betrieben mit KI-Agenten",
     "Fünf Produkte, entwickelt mit KI-Agenten: Oma (Fotorahmen), Gym (Trainingslog), Kraftkost (Kalorien), Clipper (Wissensspeicher) und Lotse (Leitstelle).", ""),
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

# Produktseiten: /oma/, /gym/ … Inhalt in src/produkte/<slug>.html, beide Sprachen in einer Datei als [[deutsch|englisch]].
# Slug: (Titel, Beschreibung) deutsch, dann englisch
PRODUCT_PAGES = {
    "oma": (("Oma: Fotos kommen an, Oma muss nichts tun – acta.systems",
             "Der digitale Bilderrahmen, der im Wohnzimmer keine Bedienung braucht. Mit Vergleich zu Nixplay, Skylight und Aura."),
            ("Oma: photos arrive, Grandma does nothing – acta.systems",
             "The digital photo frame that needs no operating in the living room. Compared with Nixplay, Skylight and Aura.")),
    "gym": (("Gym: drei Sätze, drei Tipps, notiert – acta.systems",
             "Das Trainingslog mit den Werten vom letzten Mal, Pausen-Timer und 36 Übungen. Mit Vergleich zu Hevy und Strong."),
            ("Gym: three sets, three taps, logged – acta.systems",
             "The workout log with last session's numbers, a rest timer and 36 exercises. Compared with Hevy and Strong.")),
    "kraftkost": (("Kraftkost: dein Ziel setzt ein Mensch – acta.systems",
                   "Kalorien und Gewicht mit Coach, der den Trend sieht und nicht den Teller. Mit Vergleich zu MyFitnessPal."),
                  ("Kraftkost: a person sets your target – acta.systems",
                   "Calories and weight with a coach who sees the trend, not the plate. Compared with MyFitnessPal.")),
    "clipper": (("Clipper: frag, was du gelesen hast – acta.systems",
                 "Speichert Artikel, Screenshots und PDFs und antwortet nur daraus, mit Quelle. Mit Vergleich zu Evernote, NotebookLM und Pocket."),
                ("Clipper: ask what you have read – acta.systems",
                 "Saves articles, screenshots and PDFs and answers only from those, with sources. Compared with Evernote, NotebookLM and Pocket.")),
    "lotse": (("Lotse: Agenten schlagen vor, Menschen geben frei – acta.systems",
               "Die Leitstelle, in der 9 von 20 Handlungen nie ein Agent allein macht. Mit Vergleich zu Zendesk und Intercom Fin."),
              ("Lotse: agents propose, people approve – acta.systems",
               "The control centre where 9 of 20 actions are never left to an agent alone. Compared with Zendesk and Intercom Fin.")),
}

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
              "Five products developed with AI agents: Oma (photo frame), Gym (workout log), Kraftkost (calories), Clipper (saved knowledge) and Lotse (control centre)."),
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
    if name in PRODUCT_PAGES:
        return BASE + ("/en/" if lang == "en" else "/") + name + "/"
    if lang == "de":
        return BASE + ("/" if name == "index" else f"/{name}.html")
    en = EN_NAMES[name]
    return BASE + ("/en/" if en == "index" else f"/en/{en}.html")


PERSON = {"@type": "Person", "@id": "https://actalab.org/#linus-kohl", "name": "Dr. Linus Kohl",
          "sameAs": ["https://github.com/TheCabbageBaggage"]}
# Name, Kategorie laut schema.org, Kurzbeschreibung deutsch und englisch
PRODUCTS = [
    ("Oma", "MultimediaApplication", "Digitaler Bilderrahmen für die ganze Familie", "Digital photo frame for the whole family"),
    ("Gym", "HealthApplication", "Trainingslog mit 36 Übungen und Pausen-Timer", "Workout log with 36 exercises and a rest timer"),
    ("Kraftkost", "HealthApplication", "Kalorien und Gewicht, das Tagesziel legt ein Coach fest", "Calories and weight, with a daily target set by a coach"),
    ("Clipper", "ProductivityApplication", "Speichert Links, Screenshots und PDFs und beantwortet Fragen dazu mit Quelle", "Saves links, screenshots and PDFs and answers questions about them with sources"),
    ("Lotse", "BusinessApplication", "Leitstelle, in der Agenten Störungen einordnen und Menschen entscheiden", "Control centre where agents triage incidents and humans decide"),
]


def json_ld(lang, name, title, desc):
    """Strukturierte Daten, nur mit Angaben, die auch sichtbar auf der Seite stehen."""
    en, url, home = lang == "en", page_url(lang, name), page_url(lang, "index")
    graph = [
        {"@type": "WebSite", "@id": BASE + "/#website", "url": BASE + "/", "name": "acta.systems",
         "inLanguage": ["de", "en"], "publisher": {"@id": PERSON["@id"]}},
        PERSON,
        {"@type": "WebPage", "@id": url, "url": url, "name": title, "description": desc, "inLanguage": lang,
         "isPartOf": {"@id": BASE + "/#website"}},
    ]
    if name == "index":
        graph += [{"@type": "SoftwareApplication", "name": n, "applicationCategory": cat, "url": page_url(lang, n.lower()),
                   "description": e if en else d, "creator": {"@id": PERSON["@id"]}} for n, cat, d, e in PRODUCTS]
    else:
        if name in PRODUCT_PAGES:
            graph += [{"@type": "SoftwareApplication", "name": n, "applicationCategory": cat, "url": url,
                       "description": e if en else d, "creator": {"@id": PERSON["@id"]}}
                      for n, cat, d, e in PRODUCTS if n.lower() == name]
        trail = [("Home" if en else "Start", home), (title.split(" – ")[0], url)]
        graph.append({"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(trail, 1)]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False)


def other_products(name):
    items = "".join(f'<li><a href="{n.lower()}/"><b>{n}</b><span>[[{d}|{e}]]</span></a></li>'
                    for n, _, d, e in PRODUCTS if n.lower() != name)
    return ('<section class="wahl on-dark"><div class="wrap"><h2>[[Die anderen vier|The other four]]</h2>'
            f'<ul>{items}</ul></div></section>')


def write_discovery():
    """sitemap.xml, robots.txt und llms.txt für Suchmaschinen und KI-Suchen."""
    rows = []
    for name in [p[0] for p in PAGES] + list(PRODUCT_PAGES):
        de, en = page_url("de", name), page_url("en", name)
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{l}" href="{u}"/>'
                      for l, u in (("de", de), ("en", en), ("x-default", de)))
        rows += [f"  <url><loc>{u}</loc>{alt}</url>" for u in (de, en)]
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
        'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n", encoding="utf-8")
    lines = ["# acta.systems", "", "> Software built and run with AI agents, by Dr. Linus Kohl in Vienna, Austria. "
             "Humans decide whenever money, permissions or deletion are involved.", "", "## Products"]
    lines += [f"- [{n}]({page_url('en', n.lower())}): {e}" for n, _, _, e in PRODUCTS]
    lines += ["", "## Demos with invented data"]
    lines += [f"- [{EN_META[k][0].split(' – ')[0]}]({page_url('en', k)}): {EN_META[k][1]}"
              for k in ("beispiel-pruefberichte", "beispiel-zeichnungen", "beispiel-fristen")]
    lines += ["", "## Related sites", "- [acta.lab](https://actalab.org/en/): AI lab with prototypes and a course",
              "- [cabbagebaggage](https://cabbagebaggage.net/en/): the Linux homelab behind it", "", "## Contact",
              f"- [Imprint]({page_url('en', 'impressum')})", ""]
    (ROOT / "llms.txt").write_text("\n".join(lines), encoding="utf-8")


def render(lang, name, title, desc, active):
    en = lang == "en"
    layout = (SRC / ("layout-en.html" if en else "layout.html")).read_text(encoding="utf-8")
    logo = (SRC / "logo.svg").read_text(encoding="utf-8")
    product = name in PRODUCT_PAGES
    if product:
        body = (SRC / "produkte" / f"{name}.html").read_text(encoding="utf-8") + other_products(name)
        body = body.replace("{{ICON}}", f'<img src="assets/produkte/{name}.svg" alt="" width="52" height="52">')
    else:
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
    body = re.sub(r"\[\[(.*?)\|(.*?)\]\]", lambda m: m.group(2 if en else 1), body, flags=re.S)
    html = (layout.replace("{{TITLE}}", title).replace("{{DESC}}", desc).replace("{{URL}}", page_url(lang, name))
            .replace("{{URL_DE}}", page_url("de", name)).replace("{{URL_EN}}", page_url("en", name))
            .replace("{{NAV}}", nav_html(active, NAV_EN if en else NAV, EN_NAMES if en else None))
            .replace("{{BODY}}", body))
    # Sprachumschalter: relativer Link zur Gegenseite
    if product:
        alt = f"../{name}/" if en else f"en/{name}/"
    elif en:
        alt = "../" + ("index.html" if name == "index" else f"{name}.html")
    else:
        alt = "en/" + EN_NAMES[name] + ".html"
    html = html.replace("{{LANGLINK}}", alt)
    if product:
        # Im Browser-Tab steht das Zeichen des Produkts
        html = html.replace("assets/brand/favicon.svg", f"assets/produkte/{name}-klein.svg")
        html = re.sub(r'<link rel="icon"[^>]*image/png">\n', "", html)
    html = html.replace("{{HEAD}}", '<link rel="stylesheet" href="assets/produkt.css">\n' if product else "")
    html = brand_words(html)
    html = html.replace("{{LOGO}}", logo).replace("{{JSONLD}}", json_ld(lang, name, title, desc))
    if en:
        # interne Links auf englische Dateinamen, Assets eine Ebene höher
        html = re.sub(r'href="([\w-]+)\.html(#[\w-]*)?"',
                      lambda m: f'href="{EN_NAMES.get(m.group(1), m.group(1))}.html{m.group(2) or ""}"', html)
        html = html.replace('href="assets/', 'href="../assets/').replace('src="assets/', 'src="../assets/')
        html = html.replace('href="../../', 'href="../')
    assert "{{" not in html and "[[" not in html, f"offener Platzhalter in {lang}/{name}"
    if product:
        # Die Seite liegt einen Ordner tiefer, alle relativen Verweise gehen eine Ebene höher
        html = re.sub(r'(href|src)="(?!https?:|mailto:|data:|#|/)', r'\1="../', html)
        out = ROOT / ("en" if en else "") / name / "index.html"
    else:
        out = ROOT / ("en" if en else "") / f"{EN_NAMES[name] if en else name}.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print(f"{out.relative_to(ROOT)}  {len(html)//1024} KB")


def build():
    for name, title, desc, active in PAGES:
        render("de", name, title, desc, active)
    if (SRC / "pages-en").exists():
        for name, _, _, active in PAGES:
            if (SRC / "pages-en" / f"{name}.html").exists():
                t, d = EN_META[name]
                render("en", name, t, d, active)
    for name, (de, en) in PRODUCT_PAGES.items():
        render("de", name, *de, "")
        render("en", name, *en, "")
    write_discovery()


if __name__ == "__main__":
    build()
