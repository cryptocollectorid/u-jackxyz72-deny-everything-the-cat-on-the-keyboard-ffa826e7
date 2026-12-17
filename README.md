# Deny Everything: The Cat on the Keyboard

[![make.fun](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)
[![rank](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/cryptocollectorid/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/rank.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/leaderboard)
[![reward](https://make.fun/badge/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/cryptocollectorid/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7/reward.svg)](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7)

![Entry picture](entry.png)

An entry for the [make.fun bounty](https://make.fun/bounty/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7):
a one-frame picture of a cat caught sitting on a computer keyboard,
denying everything.

The gag: an orange tabby sits squarely on an oversized keyboard, one paw
still planted on the glowing keys (a `Q` keycap has popped off and gone
flying), the other paw raised pad-out in a "wasn't me!" gesture. Enormous
glossy innocent eyes, raised brows, a tiny `o` mouth and sweat drops sell
the denial — while behind it the monitor glows with the gibberish it just
typed into `important_email.txt` ("Dear boss, qwertyuiop!!! asdkfj;…")
under a red **SENT ✓** stamp. The email is already gone. The cat did
nothing. Obviously.

## How it runs

`main.py` is stdlib-only. It validates the shipped `entry.png`
(PNG signature, IHDR 1024×1024, ≤ 1 MiB, IEND present) and copies it to
`$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`), locating
the artwork relative to its own file so the working directory doesn't
matter.

```sh
python3 -P -s main.py
```

The artwork was drawn programmatically with PIL (supersampled 2× and
downscaled with LANCZOS for clean edges).

## License

MIT — see [LICENSE](LICENSE).
