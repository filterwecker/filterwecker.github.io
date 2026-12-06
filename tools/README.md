# Filterwecker Werkzeuge (intern)
- produkte.json: Datenbasis aller Filterseiten
- gen2.py: baut alle Seiten im Website-Design: `python3 gen2.py <ordner-mit-produkte.json> <ausgabe> <ordner-mit-impressum/datenschutz>`
- gen_pins.py: rendert Pin-Bilder (1000x1500) und pins.xml: `python3 gen_pins.py <ausgabe>` (braucht Playwright + Chromium, Inter-Font)
Deploy: n8n-Workflow "Filterwecker Deploy".
