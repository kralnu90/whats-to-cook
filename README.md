# What's For Dinner?

**▶ Open the app: https://kralnugames.com/whats-to-cook/**

Pick the main things in your fridge, tap one button, and get recipe searches on BBC Good Food, Allrecipes, Jamie Oliver and Tesco Real Food. Or snap your fridge and it suggests what it can see, worked out on your phone (the photo is never uploaded). Short of something? One tap finds your nearest supermarket.

Works on any phone. Install it from the app's **Install** button (on iPhone: Share › Add to Home Screen) and it works offline.

Idea by Deepercuts. Design and testing by kralnu. Built with Claude, an AI by Anthropic. A [Kralnu Games](https://kralnugames.com) project. Free, no ads.

## For developers

Single-page PWA, no backend: `index.html`, `manifest.json`, `sw.js`, `version.json`, plus the on-device food spotter in `ml/` (see `ml/README.md` for its licences). Hosted on GitHub Pages from `main`.

Releasing a version: bump `VERSION` in `index.html`, `version.json` and the cache name in `sw.js` together, add a What's New entry, and update `NOTES.md`.
