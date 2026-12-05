# Build the USC-3N-2D standard-cell library documentation.
#
#   make venv    create .venv with Sphinx and the theme (once; needs Python >= 3.11)
#   make html    -> build/html/index.html
#   make pdf     -> one PDF per datasheet in build/latex/, also copied into build/html/
#   make serve   build the HTML and serve it on http://localhost:8000
#   make clean

PYTHON3     ?= python3
VENV        ?= .venv
PYTHON      ?= $(VENV)/bin/python
SPHINXBUILD ?= $(VENV)/bin/sphinx-build
SOURCEDIR    = source
BUILDDIR     = build
SPHINXOPTS  ?= -W --keep-going

.PHONY: all venv html pdf serve clean

all: html pdf

venv: $(VENV)/.installed
	@$(PYTHON) -c 'import sys; sys.exit(sys.version_info < (3, 11) and "$(abspath $(VENV)) uses Python < 3.11. Remove it (rm -rf $(abspath $(VENV))) and run make venv again with PYTHON3 set to a Python >= 3.11, e.g. PYTHON3=python3.11")'
$(VENV)/.installed: requirements.txt
	@$(PYTHON3) -c 'import sys; sys.exit(sys.version_info < (3, 11) and "Python >= 3.11 is required (tomllib). Use: make -C docs/stdcells venv PYTHON3=python3.11")'
	$(PYTHON3) -m venv $(VENV)
	$(VENV)/bin/pip install -q --upgrade pip
	$(VENV)/bin/pip install -q -r requirements.txt
	touch $@

html: venv
	$(SPHINXBUILD) -b html $(SPHINXOPTS) $(SOURCEDIR) $(BUILDDIR)/html

pdf: venv
	$(SPHINXBUILD) -M latexpdf $(SOURCEDIR) $(BUILDDIR) $(SPHINXOPTS) -q
	@mkdir -p $(BUILDDIR)/html
	cp $(BUILDDIR)/latex/*.pdf $(BUILDDIR)/html/

serve: html
	$(PYTHON) -m http.server -d $(BUILDDIR)/html 8000

clean:
	rm -rf $(BUILDDIR)
	find $(SOURCEDIR) -mindepth 1 -maxdepth 1 ! -name conf.py ! -name _static -exec rm -rf {} +
