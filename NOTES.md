# NOTES: What's For Dinner? (handover)

Live: https://kralnugames.com/whats-to-cook/ (GitHub Pages, `main`, root; served on the kralnugames.com custom domain, the kralnu90.github.io address redirects here)
Current version: **v0.4.0**

## What it is
Recipe finder for when you've got not much in. Three dropdowns (main / carb / veg & extras, each with "None / anything"
and a "Type my own…" option at the bottom that shows a text box), plus a "Got anything else?" fold-out with 3 free-text extras.
**Snap your fridge** (v0.4.0): photo -> on-device food spotter suggests ingredients as tap-to-add chips.
"Find recipes" shows links to recipe searches on four sites, "Short of something?" opens Google Maps for the nearest supermarket.
Credits: idea by **Deepercuts** (Kris's friend), design and testing by **kralnu**. Footer reads "Idea by Deepercuts · Made by kralnu";
Credits panel and README carry both. Use the alias "kralnu" here, not Kris's name.

## Files
- `index.html`: the whole app (HTML, CSS, JS). `VERSION` constant near the top of the script.
- `version.json`: server-side version, compared on launch to show the update banner.
- `sw.js`: network-first service worker, cache name `wfd-v<version>`; never caches `version.json`.
- `manifest.json`, `icons/`: PWA install.

## Kralnu Standard: how it maps onto a non-game app
- Main screen is the finder itself (Find recipes is the primary, biggest button). No splash or Play button, since there's no game to start.
- Top bar: Install (only when installable / iOS tip), Settings, More.
- More panel (tile grid): How to Use, What's New, Credits, Review (mailto hello@kralnugames.com), Support (Ko-fi), Get Latest Version.
- Settings: Theme (auto / light / dark), Text size, Reset saved data (with confirm). No music/SFX: the app has no audio.
  No control options: nothing to control beyond taps.
- Saving: localStorage key `wfd.v1` (picks, own-entry boxes, 3 extras, missing item, settings; old v0.2.x saves still load), saved on change, on visibility hidden and pagehide.
- Not applicable: pause menu, K-Buks, kids rules.

## Food spotter (photo suggestions)
- All on-device. See `ml/README.md` for files, licences, how the model was made, and accuracy.
- Model: TinyCLIP-ViT-40M/32 LAION (Microsoft, MIT), vision half only, 4-bit/8-bit compressed to 26 MB. Runtime: ONNX Runtime
  Web 1.31.1 (MIT), 14.8 MB wasm. First use downloads about 26 MB (GitHub Pages gzips it; 41 MB once stored) after a confirm dialog; stored in Cache Storage `wfd-ml-1`
  (kept by Get Latest Version and by the SW; removable in Settings). Bump `ML.cache` in index.html if the model changes.
- Pipeline: up to 3 square crops along the photo's long side -> image embeddings in `ml/worker.js` -> cosine vs 64 pre-computed
  label embeddings (`ml/text.bin`, 50 ingredients + 14 decoys) -> softmax x50 -> best per label across crops -> chips for labels
  >= 3%, max 6. Chips fill the matching dropdown if empty, else the first empty extra box.
- To change the ingredient list: edit `ml/make_labels.py` (needs the fp32 TinyCLIP ONNX + tokenizer from Hugging Face) and rerun.
- Rejected: MobileCLIP (Apple research-only licence, can't be used in a product); MobileNet/COCO-SSD (labels missing most
  of the app's ingredients). TinyCLIP 8M was smaller but clearly less accurate; OpenAI CLIP B/32 only slightly better at 3x the size.
- Not measured on a real phone: desktop takes ~0.3-0.6 s per photo, phones probably 1-3 s.

## Recipe search URL formats
- BBC Good Food `https://www.bbcgoodfood.com/search?q=…`
- Allrecipes `https://www.allrecipes.com/search?q=…`
- Jamie Oliver `https://www.jamieoliver.com/search/?s=…`
- Tesco Real Food `https://realfood.tesco.com/search.html?search=…`

## Known limits / to check
- The recipe URL formats were checked against how other public projects use them, **not** by loading the live sites
  (the build sandbox can't reach them). Tap each link on a real phone to confirm. Tesco is the most likely to need a tweak
  (one project used `search-field=` instead of `search=`).
- Live site checked 2026-12-11: every file serves 200 and matches the repo; full browser test suite passed on the live URL.

## Session log
- 2026-12-11: v0.1.0 MVP built and pushed. v0.2.0 brought it up to the Kralnu Standard (Settings, More panel, What's New,
  Credits, Review, Support, Install, update banner, version.json, saving, NOTES.md) and added the live link to the README.
  Live link moved to kralnugames.com (custom domain) and the live site tested.
- 2026-12-11: v0.2.1 filled in the credits: Deepercuts (idea) and kralnu (design and testing).
- 2026-12-11: v0.3.0 added "Type my own" to each dropdown and 3 extra manual ingredient boxes. Query drops blanks and
  repeated words (case-insensitive), tidies spaces; each box is capped at 40 characters.
- 2026-12-11: hub updated: new Apps section at kralnugames.com/apps/ with this app's card, an Apps door and quick tile on
  the home page, and an announcement news post. News posts use the game name "What's For Dinner?" (CSS class `wfd`).
- 2026-12-11: v0.4.0 added Snap your fridge (on-device food spotter). Allowed huggingface.co + us.aws.cdn.hf.co in the
  build environment only to fetch the model; the live app never contacts Hugging Face.
