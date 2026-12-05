# Sphinx configuration for the USC-3N-2D standard-cell library documentation.
#
# The pages (index.md, cells/*.md) are generated from the .lib / LEF files by
# ../generate.py every time Sphinx runs, so the HTML and PDF always match the library.

import sys
import tomllib
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import generate  # noqa: E402

cfg = tomllib.loads((HERE.parent / "config.toml").read_text())
_errors, datasheets = generate.generate(HERE, log=lambda s: print(s, file=sys.stderr))
if _errors:
    raise RuntimeError(f"stdcell doc generator reported {_errors} error(s), see above")

# -- Project -------------------------------------------------------------------
project = cfg["library"]["title"]
author = "USC-3N-2D contributors"
copyright = f"{date.today().year}, {author}"
version = release = ""
today_fmt = "%Y-%m-%d"

# -- General -------------------------------------------------------------------
extensions = ["myst_parser", "sphinx_immaterial"]
root_doc = "index"
source_suffix = {".md": "markdown"}
exclude_patterns = ["_build"]
myst_enable_extensions = ["colon_fence", "attrs_inline", "attrs_block"]
myst_heading_anchors = 3
suppress_warnings = ["myst.header"]
numfig = False

# -- HTML (same theme as the CHIPS Alliance / Antmicro docs) -------------------------
html_theme = "sphinx_immaterial"
html_title = project
html_show_sphinx = False
html_last_updated_fmt = today_fmt
html_static_path = ["_static"]
html_theme_options = {
    "palette": [
        {"scheme": "default", "primary": "indigo", "accent": "deep-orange",
         "toggle": {"icon": "material/weather-night", "name": "Switch to dark mode"}},
        {"scheme": "slate", "primary": "indigo", "accent": "deep-orange",
         "toggle": {"icon": "material/weather-sunny", "name": "Switch to light mode"}},
    ],
    "features": ["navigation.top", "toc.follow", "search.highlight"],
    "toc_title_is_page_title": True,
}
_repo = cfg["library"].get("repo_url", "")
if _repo:
    _root = _repo.split("/blob/")[0]
    html_theme_options.update({"repo_url": _root, "repo_name": _root.split("github.com/")[-1],
                               "icon": {"repo": "fontawesome/brands/github"}})

# -- LaTeX / PDF ---------------------------------------------------------------
latex_engine = "xelatex"
# one PDF per datasheet (Liberty library), e.g. usc-3n-2d-stdcells_fspr_rvt_tt_0p70v_25c.pdf
latex_documents = [(f"{d['dir']}/index", d["pdf"].removesuffix(".pdf") + ".tex",
                    f"{project}: " + d["id"].replace("_", r"\_"), author, "manual") for d in datasheets]
latex_show_urls = "no"
latex_elements = {
    "papersize": "a4paper",
    "pointsize": "10pt",
    "classoptions": ",openany,oneside",
    # With the LaTeX format 2026/06/01 or later (TeX Live 2026), array >= 2026/02/24 and
    # colortbl v1.0l break the 'colorrows' table style of Sphinx < 9.1.1: every table stops with
    # "TeX capacity exceeded" (sphinx-doc/sphinx#14465). Work-around from the Sphinx
    # development branch (sphinx-doc/sphinx#14889): before sphinx.sty loads them, load the
    # 2024-06-01 array release (date-based roll-back) and longtable v4.13, then make
    # \LT@p@ftntext \long again as hyperref expects.
    # The roll-back runs only if the format is 2026/06/01 or later and both roll-back files
    # exist. With the normal TeX Live 2025 format (xelatex), this code loads nothing, also when
    # the latex-dev files are installed. The TeX Live 2025 latex-dev format (xelatex-dev)
    # reports 2026-06-01, so there the roll-back runs; that build also works.
    "passoptionstopackages": r"""
\makeatletter
\newif\ifusc@tblrollback
\@ifl@t@r\fmtversion{2026/06/01}{%
  \IfFileExists{array-2024-06-01.sty}{%
    \IfFileExists{longtable-2020-01-07.sty}{\usc@tblrollbacktrue}{}}{}}{}
\ifusc@tblrollback
  \RequirePackage{array}[=2024-06-01]
  \RequirePackage{longtable}[=v4.13]
  \long\expandafter\def\expandafter\LT@p@ftntext\expandafter#\expandafter1\expandafter
    {\LT@p@ftntext{#1}}
\fi
\makeatother
""",
    "fontpkg": r"""
% Fonts: TeX Live (e.g. MacTeX) ships them as files in its own tree, found by file name.
% Debian / Ubuntu ship them as system fonts (fonts-texgyre, fonts-dejavu-*), found by name.
\IfFontExistsTF{texgyrepagella-regular.otf}{%
  \setmainfont{texgyrepagella}[Extension=.otf, UprightFont=*-regular, BoldFont=*-bold,
    ItalicFont=*-italic, BoldItalicFont=*-bolditalic]
  \setsansfont{texgyreheros}[Extension=.otf, UprightFont=*-regular, BoldFont=*-bold,
    ItalicFont=*-italic, BoldItalicFont=*-bolditalic]
}{%
  \setmainfont{TeX Gyre Pagella}
  \setsansfont{TeX Gyre Heros}
}
\IfFontExistsTF{DejaVuSansMono.ttf}{%
  \setmonofont{DejaVuSansMono}[Extension=.ttf, BoldFont=*-Bold, ItalicFont=*-Oblique,
    BoldItalicFont=*-BoldOblique, Scale=0.85]
  \newfontfamily\symfont{DejaVuSans}[Extension=.ttf]
}{%
  \setmonofont{DejaVu Sans Mono}[Scale=0.85]
  \newfontfamily\symfont{DejaVu Sans}
}
\usepackage{newunicodechar}
\newunicodechar{⊕}{{\symfont ⊕}}
\newunicodechar{↑}{{\symfont ↑}}
\newunicodechar{↓}{{\symfont ↓}}
\newunicodechar{→}{{\symfont →}}
\newunicodechar{←}{{\symfont ←}}
""",
    # one chapter per cell: compact chapter headings instead of the big "Chapter N" pages
    "fncychap": "",
    "preamble": r"""
\titleformat{\chapter}{\normalfont\sffamily\Huge\bfseries\color{TitleColor}}{\thechapter}{0.6em}{}
\titlespacing*{\chapter}{0pt}{0pt}{1.2em}
\usepackage{pdflscape}
\setcounter{tocdepth}{1}
\renewcommand{\arraystretch}{1.1}
""",
    "sphinxsetup": "TitleColor={rgb}{0.16,0.21,0.58}, InnerLinkColor={rgb}{0.16,0.21,0.58}",
}
latex_table_style = ["booktabs", "colorrows"]
