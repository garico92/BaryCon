# Build the BaryCon documentation:   make html     -> _build/html/index.html
SPHINXBUILD ?= sphinx-build
SOURCEDIR    = .
BUILDDIR     = _build

html:
	$(SPHINXBUILD) -b html "$(SOURCEDIR)" "$(BUILDDIR)/html" $(SPHINXOPTS)
	@echo "Open $(BUILDDIR)/html/index.html in your browser."

clean:
	rm -rf "$(BUILDDIR)" generated

.PHONY: html clean
