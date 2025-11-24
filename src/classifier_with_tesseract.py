import torch
import sys
import json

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

def run_tesseract(image_path):
    width, height = image.size
    data = pytesseract.image_to_data(image, output_type=Output.DICT)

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

    return words, boxes


if __name__ == "__main__":
    image_path = sys.argv[1]
    image = Image.open(image_path).convert("RGB")
    words, boxes = run_tesseract(image)

    # model_name = "fahmiaziz/LayoutLMv3-wildreceipt" find total and some subtotals
    model_name = "parandhamudu/layoutlmv3-invoice" # find a lot of things, to test
    # model_name = "NLPmonster/layoutlmv3-for-receipt-understanding" also interesting
    # model_name = "janodis/layoutlmv3-receipts" no
    # model_name = "ahlem-phantom/layoutlmv3-invoice-model" also interesting
    # model_name = "smitbutle/layoutlmv3-finetuned-invoice" no
    # model_name = "Panant/layoutlmv3-finetuned-invoice" no
    # model_name = "pradyumna0/layoutlmv3-finetuned-invoice" meh
    # model_name = "ahlem-phantom/layoutlmv3-invoice-model" no
    # model_name = "atatavana/passive_invoices_v4.7_refined" no
    # model_name = "hmart824/layoutlmv3-finetuned_invoices-7" ?? no
    # model_name = "riteshbehera857/layoutlmv3-finetuned-ubiai-dataset-invoice-6" no
    # model_name = "Mickeymarsh02/layoutlmv3-multimodel-finetuned-invoices03" no
    # model_name = "oussama/layoutlmv3-finetuned-invoice" no
    # model_name = "albertosei/receipt_model_layoutlmv3_2" no
    # model_name = "NLPmonster/layoutlmv3-for-complete-receipt-understanding" meh
    processor = LayoutLMv3Processor.from_pretrained(model_name, apply_ocr=False)
    model = LayoutLMv3ForTokenClassification.from_pretrained(model_name)

    encoding = processor(
        image,
        text=words,
        boxes=boxes,
        return_tensors="pt",
        truncation=True,
        padding="max_length",
        max_length=512,
    )

    with torch.no_grad():
        outputs = model(**encoding)

    logits = outputs.logits
    predictions = logits.argmax(-1).squeeze().tolist()
    labels = model.config.id2label
    word_ids = encoding.word_ids()

    output = {}
    for w, p in zip(word_ids, predictions):
        if w != None:
            output.setdefault(words[w], []).append(labels[p])

    with open(sys.argv[2], 'w') as f:
        json.dump(output, f)
