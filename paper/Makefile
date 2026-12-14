# Build with latexmk (TeX Live / MacTeX) or tectonic.
.PHONY: pdf clean

pdf:
	@command -v latexmk >/dev/null && latexmk -pdf -outdir=build main.tex \
	  || tectonic --outdir build main.tex

clean:
	rm -rf build
