# Standard-cell library documentation

Sphinx sources for the USC-3N-2D standard-cell datasheets (HTML and PDF), one datasheet per Liberty
library (e.g. `FSPR_RVT_TT_0p70V_25C`, `BPR_RVT_TT_0p70V_25C`). The cell pages are
generated from the Liberty (`.lib`) and LEF files on every build, so they always match the library.

Requirements:

- Python 3.11 or later (`generate.py` uses `tomllib`). If `python3` is older, run
  `make -C docs/stdcells venv PYTHON3=python3.11`. If `docs/stdcells/.venv` was made with an
  older Python, remove it first (`rm -rf docs/stdcells/.venv`); `make` stops with this hint.
- For `make pdf`: XeLaTeX and `latexmk`, the TeX Gyre and DejaVu fonts, and these LaTeX packages:
  polyglossia, newunicodechar, wrapfig, capt-of, needspace, tabulary, varwidth, parskip, hypcap,
  cmap, upquote, colortbl, fancyhdr, titlesec, pdflscape, pict2e, ellipse, framed.
  On Debian/Ubuntu, the packages that the CI workflow installs give all of them. A minimal TeX Live
  (e.g. TinyTeX) needs them installed with `tlmgr install`, together with the font packages
  `tex-gyre` and `dejavu`. The PDF build is tested with TeX Live
  2025; TeX Live 2026 fails in `tabulary` (#55). If a PDF build fails, run
  `make -C docs/stdcells clean` before you try again.

```sh
make -C docs/stdcells venv    # once: Sphinx, MyST and sphinx-immaterial into docs/stdcells/.venv
make -C docs/stdcells html    # -> docs/stdcells/build/html/index.html
make -C docs/stdcells pdf     # -> one PDF per datasheet in docs/stdcells/build/latex/ (needs XeLaTeX)
make -C docs/stdcells serve   # build the HTML and serve it on http://localhost:8000
```

| File | Purpose |
| --- | --- |
| `descriptions/<FAMILY>.md` | **Edit these.** One per cell family, existing or planned. TOML front matter (`title`, `category`, `function`, `priority`, `planned_drives`, optional `status` / `function_mismatch`) between `+++` lines, then free Markdown ([MyST](https://myst-parser.readthedocs.io)). |
| `descriptions/cells/<CELL>.md` | Optional notes for a single cell (e.g. `INVx16.md`). |
| `config.toml` | One `[[variants]]` entry per datasheet (`.lib` / LEF paths, one path or a list for add-on libraries, Vt, corner), categories, summary operating point, planned library-wide additions. |
| `generate.py` | Parses the `.lib` / LEF files and writes the MyST pages into `source/` (git-ignored). `source/conf.py` runs it. |
| `source/conf.py` | Sphinx configuration (theme, LaTeX). |

To add a planned cell, create `descriptions/<FAMILY>.md` with `planned_drives`. Listed drive strengths
are marked **Planned** until the cell is in the `.lib`, then they get their full datasheet
automatically. The build
fails if a description's `function` does not match the `.lib` truth table.

## Publishing to GitHub Pages

The workflow `.github/workflows/stdcell-docs.yml` builds the HTML and PDF on pull requests and on
pushes to `main`. Deployment to GitHub Pages is off by default. A maintainer turns it on in two steps:

1. Settings → Pages → Build and deployment → Source: **GitHub Actions**.
2. Settings → Secrets and variables → Actions → Variables: add the repository variable
   `STDCELL_DOCS_DEPLOY` with the value `true`.

After that, each push to `main` that changes the docs or the library files (and each manual run on
`main`) publishes the docs.
