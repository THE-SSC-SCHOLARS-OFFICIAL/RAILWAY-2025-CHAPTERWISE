# RAILWAY PYQ HUB (chapterwise)

Open `index.html` (works on double-click and on GitHub Pages).

- Math, Reasoning, GK, Science, Computer: subject -> chapter -> sub-topic dropdowns + topic search
- +1 / -0.33, timing from the JSON
- Test engine, attempts history, Saved questions, Response Sheet PDF, Backup / Restore

## Rebuild data
    python tools/build_data.py --chapterwise source/RAILWAY.json
then bump `dataVersion` in `assets/config.js`. Never delete `tools/codes.json`.

## WeasyPrint PDF
In the PDF tab press Download HTML, then `python tools/make_pdf.py Response-c0001.html`
