{ pkgs ? import <nixpkgs> { } }:

pkgs.mkShell {

  buildInputs = with pkgs; [
    gnumake
    poppler-utils

    tesseract4
    jq

    pandoc
    pango
    texliveSmall

    # black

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
    rustfmt
    rustc
    bacon

    nixfmt
  ];

}
