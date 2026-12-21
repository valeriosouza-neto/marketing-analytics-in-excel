# Marketing Analytics: From Numbers to Decisions

An Excel-first, scaffolded instructional Quarto book for marketing, tourism and service management students. The first twenty chapters adapt topics from Weathers and Swain (2024), DOI [10.1057/s41270-024-00306-1](https://doi.org/10.1057/s41270-024-00306-1), and their supplemental exercises. Chapters 21–35 are original extensions. All practice data are synthetic.

## Start reading

Open **preview.html** for a portable, offline, single-file reader preview (generated with Pandoc, not the Quarto site). The standalone preview embeds the practice datasets and figures, so chapter-specific CSV downloads work without extracting the repository. The preview reflects the revised draft; regenerate after editing using scripts/render_preview.py (requires Pandoc and PyYAML) or use Quarto instead.

## Preview locally using Quarto

1. Install [Quarto](https://quarto.org/docs/get-started/) for your OS.
2. Unzip the project and open a terminal in the project directory (the folder containing _quarto.yml).
3. Run:

   ```bash
   quarto preview
   ```

4. Generate the entire HTML book in _book/:

   ```bash
   quarto render --to html
   ```

The HTML book is configured with grouped chapters, table of contents, search and data files. No R or Python is required for Quarto rendering: charts are pre-rendered and manuscript content is Markdown/Quarto.

## Publish to GitHub Pages

1. Create a new repository, e.g. `marketing-analytics-book`, in your GitHub account. Do not initialise a conflicting README if using the commands below.
2. Extract the archive and upload the **contents of the project folder**, including hidden `.github` directory, to the repository root. Edit the working author attribution and draft label if desired. Set an appropriate licence after reviewing content.
3. Go to **Settings → Pages → Build and deployment → Source → GitHub Actions**.
4. Push to `main` or choose **Actions → Render and publish Quarto book → Run workflow**. The workflow installs Quarto, renders HTML and deploys via GitHub Pages.
5. When the workflow succeeds, the URL appears in Settings → Pages; typical repository site URL: `https://YOUR-USERNAME.github.io/marketing-analytics-book/`.

Optional terminal approach, after creating an empty repository:

```bash
git init
git add .
git commit -m "Initial draft of marketing analytics book"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/marketing-analytics-book.git
git push -u origin main
```

Do not upload personal viewing records or proprietary data. No GitHub account has been accessed and the project has not been published.

## Structure

- `index.qmd` — preface and learning pathway
- `introduction.qmd` — linked overview of all 35 methods (unnumbered to preserve chapter numbering)
- `01-*.qmd` to `35-*.qmd` — individual chapters
- `appendix-*.qmd` — source crosswalk, Excel guide, metric dictionary, instructor/capstone guide
- `references.qmd` — scholarly and technical reading
- `data/` — 35 downloadable CSV practice datasets; catalogue identifies chapter and row count
- `figures/` — 45 original charts plus two instructional spreadsheet diagrams, PNG and SVG formats
- `scripts/build_book.py` — deterministic source generator for chapters, CSVs and figures
- `scripts/verify_book.py` — structural and numerical sanity checks
- `.github/workflows/publish.yml` — GitHub Pages workflow
- `styles.css` — book typography
- `preview.html` — portable combined reader; not canonical Quarto output

## Editing and regeneration

Edit individual chapter .qmd files directly. Change _quarto.yml for title, author and structure. Practice CSVs open in Excel; students save work as .xlsx. To reproduce the generated materials:

```bash
python -m pip install -r requirements.txt
python scripts/verify_book.py
```

**Important:** The original generator overwrites chapter prose and charts. The revised QMD files are the authoritative manuscript; do not run the original generator unless intentionally rebuilding the initial edition. The annotation script and text are preserved for provenance. Quarto rendering does not run these scripts.

## Validation and release status

This is an educational draft. Structural links, representative calculations and reader preview were structurally checked during preparation. Quarto itself was not installed in the authoring environment, so the Quarto build and remote deployment were not executed there; run `quarto preview` and inspect the GitHub Actions log. The reader preview uses an independent HTML renderer; browser layout and interactions should be checked on the target device. Excel instructions use CSV inputs rather than pre-completed .xlsx solution files; students build the calculations. Ribbon wording can vary by Excel version/platform, and formulas should be independently tested by the author in the intended edition. Review sources, attribution, author details, accessibility, exercise wording and licensing before release.

## Suggested Citation

If you use this book or its accompanying educational materials,
please cite:

Souza-Neto, V. R. (2026). *Marketing Analytics: From Numbers
to Decisions*.
https://valeriosouza-neto.github.io/marketing-analytics-in-excel/

## Licence

Except where otherwise noted, this book and its accompanying
educational materials are licensed under a
[Creative Commons Attribution 4.0 International Licence (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/).

Users are encouraged to share, adapt and reuse these materials
with appropriate attribution to the original source.
