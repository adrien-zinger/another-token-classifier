IMAGES := $(wildcard .target/imgs/*.png)
JSONS := $(patsubst .target/imgs/%.pdf, .target/jsons/%.json, $(IMAGES))

jsons: $(JSONS)

.target/jsons/%.json: .target/imgs/%.png
	python src/classifier_with_tesseract.py $< $@
