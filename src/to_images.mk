PDFS := $(wildcard pdfs/*.pdf)
TRANSLATEDS := $(patsubst pdfs/%.pdf, .target/en/%.pdf, $(PDFS))
IMAGES := $(patsubst pdfs/%.pdf, .target/imgs/%, $(PDFS))

images: $(IMAGES)

.PRECIOUS: .target/txts/%.txt
.target/txts/%.txt: pdfs/%.pdf
	mkdir -p .target/txts
	pdftotext -layout -f 1 -l 2 $< $@

.target/imgs/%: .target/en/%.pdf
	mkdir -p $@
	pdftoppm -jpeg -r 300 $< $@/$(basename $(<F))

.PRECIOUS: .target/en/%.txt
.target/en/%.txt: .target/txts/%.txt
	mkdir -p .target/en
	trans :en -i $< -o $@

.target/en/%.ps: .target/en/%.txt
	mkdir -p .target/en
	cat $< | iconv -c -f utf-8 -t iso-8859-1//TRANSLIT | enscript -o $@

.PRECIOUS: .target/en/%.pdf
.target/en/%.pdf: .target/en/%.ps
	ps2pdf $< $@
