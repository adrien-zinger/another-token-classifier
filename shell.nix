{ pkgs ? import <nixpkgs> {} }:

pkgs.mkShell {

  buildInputs = with pkgs; [
	gnumake
	poppler-utils

	tesseract4
	jq

	pandoc
	texliveSmall

	ghostscript
	enscript

	translate-shell

	python313Packages.beautifulsoup4
	python313Packages.easyocr
	python313Packages.pillow
	python313Packages.pytesseract
	python313Packages.torch
	python313Packages.transformers

	cargo
	rustc
	bacon
  ];

}
