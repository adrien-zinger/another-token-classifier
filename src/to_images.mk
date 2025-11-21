PDFS := $(wildcard pdfs/*.pdf)
IMAGES := $(patsubst pdfs/%.pdf, .target/imgs/%.png, $(PDFS))

images: $(IMAGES)

.PRECIOUS: .target/txts/%.txt
.target/txts/%.txt: pdfs/%.pdf
	mkdir -p .target/txts
	pdftotext -layout -f 1 -l 2 $< $@

.target/imgs/%.png: .target/en/%.txt
	mkdir -p .target/imgs
	pango-view --font=mono -qo $@ $<

.PRECIOUS: .target/en/%.txt
.NOTPARALLEL: .target/en/%.txt
.target/en/%.txt: .target/txts/%.txt
	mkdir -p .target/en
	file2json/target/debug/file2json $< $@

.target/en/%.ps: .target/en/%.txt
	mkdir -p .target/en
	cat $< | enscript -o $@

.PRECIOUS: .target/en/%.pdf
.target/en/%.pdf: .target/en/%.ps
	ps2pdf $< $@
