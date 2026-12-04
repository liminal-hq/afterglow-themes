# Setup art

The Afterglow art for ReactOS Setup and the live disc's first page: `setup-watermark.svg` (164 × 400), `setup-header.svg` (49 × 49) and `live-logo.svg` (320 × 159, rendered as a colour bitmap and an 8-bit alpha mask). `gen_setup.py` writes the masters, `render.py` renders the exact bitmaps, `test_setup.py` checks them against the briefs, and `SHA256SUMS` and `SHA256SUMS.masters` pin the bitmaps and the masters.

See [docs/reactos-desktop-setup.md](../../docs/reactos-desktop-setup.md) for what each bitmap replaces, the render and how to change a master.

```sh
python3 desktop/setup/render.py desktop/build/setup
python3 desktop/setup/test_setup.py
```
