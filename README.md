# acta-homepage — actasystems.eu

Statische Seite von acta.systems: fünf Produkte (Oma, Gym, Kraftkost, Clipper, Lotse), die Arbeitsweise mit
KI-Agenten und Demos für die Industrie. Die Seite zeigt Projekte, sie enthält keine Angebote und keinen Shop.
Kein JavaScript, keine Cookies, keine externen Abrufe. Gemeinsames acta-CI mit acta.lab
(Petrol `#285d66`, Tinte `#071012`, Papier `#f7f4ef`, Inter und JetBrains Mono selbst gehostet).
„systems“ hat immer eine andere Farbe als „acta“: auf hellem Grund Petrol, auf dunklem `#8fb4ba`.

## Aufbau

| Pfad | Inhalt |
|---|---|
| `src/pages/*.html` | Inhalt jeder Seite (nur `<main>`). **Texte hier ändern.** |
| `src/pages-en/*.html` | englische Fassung, gleiche Dateinamen; Ausgabe unter `en/` mit englischen Dateinamen |
| `src/produkte/<slug>.html` | Produktseiten `/oma/`, `/gym/`, `/kraftkost/`, `/clipper/`, `/lotse/`. Beide Sprachen in einer Datei: `[[deutsch\|englisch]]`. Titel in `PRODUCT_PAGES` |
| `assets/produkt.css`, `assets/produkte/` | Gestaltung und Zeichen der Produktseiten. `<slug>-klein.svg` ist die vereinfachte Fassung für unter 48 Pixel und den Browser-Tab |
| `src/layout-en.html`, `src/partials-en/` | englischer Rahmen und englische Grafiken |
| `src/layout.html` | Kopf, Navigation und Fuß für alle Seiten |
| `src/partials/*` | Produktskizzen (`p-*.html`) und Grafiken der Beispiele, eingebunden mit `{{PART:name}}` |
| `src/build.py` | baut die Seiten; enthält die Seitenliste mit Titel und Beschreibung |
| `assets/site.css` | Gestaltung |
| `assets/familie.css` | Leiste und Abschlussblock, die alle drei Seiten verbinden (cabbagebaggage.net, actalab.org, actasystems.eu). In allen drei Projekten identisch halten |
| `assets/brand/`, `assets/fonts/` | Logo, Favicon, OG-Bild, Schriften (OFL) |
| `*.html` im Wurzelverzeichnis, `en/*.html` | **generiert**, nicht direkt bearbeiten |

```bash
python3 src/build.py          # nach jeder Änderung an src/
```

Seiten: Start, Use Cases (Berichte, Zeichnungen, Termine), Über uns, Kontakt, Impressum,
Datenschutz. Der Datenschutz nennt 14 Tage für Server-Protokolle. Das entspricht der Log-Rotation von Traefik (`/etc/logrotate.d/traefik-access`).

## Produktseiten: Zahlen und Vergleiche

Jede Zahl stammt aus dem Code des Produkts, jeder Vergleich verlinkt eine Seite des Herstellers und nennt das Abrufdatum.
Ändert sich ein Produkt oder eine Quelle, die Seite nachziehen. Was nicht gemessen ist, steht unter „Noch nicht gemessen“.
Das Dockerfile legt Verweise an, damit auch `/Clipper` mit großem Anfangsbuchstaben funktioniert.

## Suchmaschinen und KI-Suchen

`build.py` erzeugt auch `sitemap.xml`, `robots.txt`, `llms.txt` und die strukturierten Daten (JSON-LD) im Kopf jeder Seite.
Produktnamen und Kurzbeschreibungen dafür stehen in `PRODUCTS`. Nur Angaben eintragen, die auch auf der Seite sichtbar sind.

## Englische Fassung

Seiten unter `/en/` (examples, about, contact, imprint, privacy …).
Jede Seite hat einen Sprachumschalter DE/EN und `hreflang`-Verweise. Links in `src/pages-en/`
behalten die deutschen Dateinamen, `build.py` schreibt sie auf die englischen um (`EN_NAMES`).
Titel und Beschreibungen der englischen Seiten stehen in `EN_META`.

## Deploy

```bash
docker compose up -d --build
```
