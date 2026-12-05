# ReactOS desktop animations

The file operation dialog of Explorer plays an animation while it works: papers flying from one folder to another for a copy or a move, and into a bin for a delete. `shell32.dll` holds them as AVI resources and `shlfileop.cpp` hands them to the animation control. The Afterglow versions are drawn by `desktop/avi/gen_avi.py` and keep everything about the stock files except the picture.

| File                  | Resources in `shell32.dll` | Plays for                                          | Frames |
| --------------------- | -------------------------- | -------------------------------------------------- | ------ |
| `160+161+167+168.avi` | 160, 161, 167, 168         | Copy and move (one file serves all four resources) | 24     |
| `164+169.avi`         | 164, 169                   | Delete                                             | 38     |

Both are 272 × 60, 8-bit with a 256-colour table, Microsoft RLE8 (`BI_RLE8`, handler `mrle`), 10 frames a second and without sound, like the stock files (`160+161+167+168.avi` and `164+169.avi` in `dll/win32/shell32/res/avis`). The other stock AVIs (150 to 152, 162, 163, 170) are not played by anything in the 0.4.16 tree and stay.

## The picture

The copy loop has four papers a quarter of the loop apart, each rising out from behind the flap of the folder on the left, arcing across and dropping in behind the flap of the folder on the right, so the loop is seamless. The delete loop is the same papers dropping into a rose bin. The folders are the icon set's gold folder and the bin is its rose, so the dialog matches the Explorer icons beside it. Nothing is traced from the stock animations or any other art.

Every frame is a key frame (no delta frames), so a player can start or seek anywhere. The first palette entry is the classic cream the dialog sits on, `RGB(212, 208, 200)`, and the top left pixel of every frame is that entry, so the animation control's transparent mode (which takes the background from the first pixel) and a plain draw look the same.

## Build and check

```sh
python3 desktop/avi/gen_avi.py desktop/build/avi
(cd desktop/build/avi && sha256sum 160+161+167+168.avi 164+169.avi > ../../avi/SHA256SUMS)
(cd desktop/avi && sha256sum gen_avi.py > SHA256SUMS.masters)
```

`bun run check:desktop` renders the files again and compares them with `desktop/avi/SHA256SUMS`, and `scripts/render-avi.test.mjs` parses the AVI structure and decodes every frame. `desktop/build/avi/copy-frames.png` and `delete-frames.png` are contact sheets of every frame, six to a row.

## Checking that ReactOS plays them

The test above shows the files are well formed and `ffprobe` reads them as 272 × 60 `msrle` at 10 frames a second, but only ReactOS shows that its animation control and `msrle32` play them. On a disc built with the files in place, in QEMU with a mouse (`scripts/qemu-shots.py`):

1. Copy a folder with a few hundred files from one place to another with Explorer and take frames while the dialog is up. Nothing shows if the copy finishes too fast, so copy a few megabytes of small files.
2. Delete a folder of the same size with Shift+Delete, which skips the Recycle Bin and shows the delete dialog.
3. Expect the folder, the flying papers and the destination in the dialog, on the cream with no hard edge round the picture. A black or blank area where the animation should be means the control did not take the file.
