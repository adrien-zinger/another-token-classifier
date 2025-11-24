IMAGES := $(wildcard .target/imgs/*.png)
JSONS := $(patsubst .target/imgs/%.png, .target/jsons/%.json, $(IMAGES))

jsons: $(JSONS)

.target/jsons/%.json: .target/imgs/%.png
	mkdir -p .target/jsons
	python src/classifier_with_tesseract.py $< $@
