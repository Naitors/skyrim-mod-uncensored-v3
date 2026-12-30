# Eira: her final look (29 December 2026)

SPOILERS.

**Made.** The same two crossed needles, the netted knot and the tools at the hip, with half the triangles. New: a length of the gold thread goes through her right earlobe, a knot in front, the needle still on it, down to the jaw. It is part of the needles' mesh, so it is always there and costs no draw call. The locks that run from her hair into the knot begin inside the hair now instead of standing up like petals.

| | Before | Now |
|---|---|---|
| needles | 12,240 triangles, 3 draws | about 5,500, 3 |
| tools | 9,072, 5 | about 4,800, 3 (no jet, no white thread) |

Nothing goes into the skull. Needles: always. Tools: gone with "Plainer, please".

**Texts.** None speaks against it.

**For the PC.** The knot has to be the hair's only knot: give her made face black hair that is smooth and close to the head at the back. The right ear has to be free of hair. Whether the thread goes through the lobe or floats beside it (`nudge` moves only the whole piece: if the ear of the face she gets sits elsewhere, say so and move `L` in `look_eira.py`). Whether the tools lie on the 1660 gown's skirt: it is wider at the hip than her fallback, so they may sink in; push `eira_chatelaine` out with `nudge` by what `look.py fit` measures.

**Only the headset.** Whether 36 units of crossed needles brush a doorway or somebody's face at the table; they are 0.5 m from tip to tip.
