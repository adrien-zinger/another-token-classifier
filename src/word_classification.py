import torch
import sys

from transformers import LayoutLMv3Processor, LayoutLMv3ForTokenClassification
from PIL import Image
import pytesseract
from pytesseract import Output

def normalize_bbox(bbox, width, height):
    x, y, w, h = bbox
    return [
        int(1000 * x / width),
        int(1000 * y / height),
        int(1000 * (x + w) / width),
        int(1000 * (y + h) / height),
    ]

def run_tesseract(image_path, lang="ita"):
    image = Image.open(image_path).convert("RGB")
    width, height = image.size

    data = pytesseract.image_to_data(image, lang=lang, output_type=Output.DICT)

    words = []
    boxes = []

    n = len(data["text"])
    for i in range(n):
        word = data["text"][i].strip()
        if not word:
            continue

        x = data["left"][i]
        y = data["top"][i]
        w = data["width"][i]
        h = data["height"][i]

        words.append(word)
        boxes.append(normalize_bbox((x, y, w, h), width, height))

    return image, words, boxes

def run_layoutlmv3(image, words, boxes):
    model_name = "Theivaprakasham/layoutlmv3-finetuned-invoice"
    processor = LayoutLMv3Processor.from_pretrained(model_name, apply_ocr=False)
    model = LayoutLMv3ForTokenClassification.from_pretrained(model_name)

    encoding = processor(
        image,
        text=words,
        boxes=boxes,
        return_tensors="pt",
        truncation=True,
        padding="max_length",
        max_length=512
    )

    with torch.no_grad():
        outputs = model(**encoding)

    logits = outputs.logits
    predictions = logits.argmax(-1).squeeze().tolist()
    labels = model.config.id2label

    return predictions, labels

if __name__ == "__main__":
    image_path = sys.argv[1]

    print("Running Tesseract OCR...")
    image, words, boxes = run_tesseract(image_path)
    print(f"Found {len(words)} words")

    predictions, labels = run_layoutlmv3(image, words, boxes)

    for w, p in zip(words, predictions[:len(words)]):
        print(f"{w:20s} → {labels[p]}")
