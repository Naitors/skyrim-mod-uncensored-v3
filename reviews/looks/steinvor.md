# Steinvor: her final look (29 December 2026)

SPOILERS.

**Made.** The crown as it was. New: a wren's nest, last year's and empty, in the gap at the back of the battlements (`murnest`, `more`). Straw gone gray: the one thing on her that nobody carved.

| | Triangles | Draws |
|---|---|---|
| crown | 2,452 | 1 |
| nest | 1,512 | 1 |
| the merlon he may put back | 486 | 2 |

**Stone.** One matte wash over skin, hair and armor (`TM_StoneShader`): no shine, no pulse. Tallest of all at 1.10.

**For the PC.** Her made face: hair up and close to the head, no physics in it. No physics in her outfit either. Whether her pinned hair fills the inside of the crown and pushes into the nest. Whether the wash takes the shine off the outfit's metal; if not, the local copy gets a dull picture.

**Only the headset.** Whether 1.10 reads as clearly the tallest when she stands beside the lady of the castle at 1.06.

**On watch she is herself** (`TM_Guard.psc`: `Herself`, `Hold`, `Settle`, `Drop`). Put on her spot where he can't see it, dressed, in her pose for a second, then `EnableAI(False)` and `SetRestrained(True)`; again after every load and every time he comes in; never on a raid night. Until she has come down for the first time her name reads "Statue". Tests: `checks/try_guard.py watch`.

**For PC-FINISH.md, a step after the outfits:** stand in front of her at noon (plinth in the hall) for a minute: nothing may move, no breathing, no blinking, no cloth. Go out, come in, save and load in front of her: the same pose each time, never arms spread. Point at her: "Statue" before she has come down, her name after. If any of it fails: `"watch": "carving"` in `data/house.json`, build again, and say so in the report.

**For PC-FINISH.md, in the light step:** none.
