.PHONY: images jsons

images:
	make -C . -f src/to_images.mk images
jsons:
	make -C . -f src/to_map.mk jsons
