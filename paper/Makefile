# Build with latexmk (TeX Live / MacTeX) or tectonic.
.PHONY: pdf clean

pdf:
	@command -v latexmk >/dev/null && latexmk -pdf -outdir=build main.tex \
	  || (mkdir -p build && tectonic --outdir build main.tex)

clean:
	rm -rf build
