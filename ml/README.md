# Food spotter (on-device)

Everything in this folder runs in the browser. Photos never leave the phone.

| File | What it is | Licence |
|---|---|---|
| `spotter.onnx` | Image half of **TinyCLIP-ViT-40M-32-Text-19M-LAION400M** (Microsoft) | MIT, `LICENSE-TinyCLIP.txt` |
| `ort.wasm.min.js`, `ort-wasm-simd-threaded.mjs`, `ort-wasm-simd-threaded.wasm` | **ONNX Runtime Web 1.31.1** (Microsoft), unmodified | MIT, `LICENSE-onnxruntime.txt` |
| `text.bin`, `labels.json` | Pre-computed text embeddings for the app's ingredient list | Made by `make_labels.py` |
| `worker.js` | Runs the model off the main thread | Part of this app |

## How `spotter.onnx` was made (modifications to the original model)
1. Started from `onnx-community/TinyCLIP-ViT-40M-32-Text-19M-LAION400M-ONNX` (`onnx/model.onnx`, fp32).
2. Extracted the vision tower only (`pixel_values` -> `image_embeds`).
3. Quantised MatMul weights to 4-bit (MatMulNBits, block 32, symmetric) and the patch-embedding Conv to 8-bit (dynamic, uint8). 159 MB -> 26 MB.

## How `text.bin` was made
`make_labels.py` runs the original fp32 text tower once per label with three prompt templates, averages and normalises them,
and writes 64 x 512 float32 vectors (50 ingredients + 14 decoys such as fruit and empty shelves). `labels.json` holds the
names, which dropdown each one fills, and the logit scale (50).

## Accuracy (tested 2026-12-11)
- 152 single-item photos (Food_Ingredients, CC-BY 4.0): right first guess 95%, in top 3 100%.
- 85 mixed food/fridge photos (nevera-ingredients eval, CC-BY 2.0): at the app's 3% cut-off it suggests about 4 items per photo and
  finds 63% of the labelled ingredients. Meat, tins and dry goods had no labelled test photos, so they are untested.
