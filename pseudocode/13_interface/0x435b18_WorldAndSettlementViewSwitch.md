# 0x435b18 WorldAndSettlementViewSwitch
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435b18 |
| Name | WorldAndSettlementViewSwitch |
| Range | 0x435b18-0x435b3f 39 sha256:99b15839aa3f6fc0edb17af1e0ee716c9963b151a5f6a9facbea39f0eb6b790a |
| System | 13 |
| File | 13_interface/0x435b18_WorldAndSettlementViewSwitch.md |
| Status | written |
| Build order | 19 |
| Tracker | 1140 |
| Rules | UI U5 + F37.1; F23.6 |
| Arguments | cdecl; none |
| Returns | none (eax is 0) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement) |
| Writes | 0x47802c:u32 view switch in progress (1 during the switch, then 0; read only by the map-area timer tick 0x4257c9 at 0x4257d1); 0x47fa9c:u32 view (bit 0 flipped: 0 world <-> 1 settlement) |
| Random | none |
| Calls | 0x430a1d PointerPictureRemove; 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x434f00 ZoomInOrOutCommand; 0x441fd2 TerritoriesRefreshAtEndOfTurn |
| Data | none |
| Tests |  |

## What it does

Switches between the world view and the settlement view: with the view-switch flag 0x47802c set to 1 (the map-area timer tick 0x4257c9 skips its own work while it is set), lets go of any picture on the pointer without its drop routine (PointerPictureRemove 0x430a1d; the relayout does so again), flips the view 0x47fa9c between 0 (world) and 1 (settlement), lays out and draws the new view (MapAreaLayOutAgainAndRedraw 0x4253ce, whose layout opens the settlement view at the settlement cell of the current territory 0x478014), then sets the flag back to 0.

## How it is used

Called by Zoom In / Zoom Out 0x434f00 at 0x434fa2, after that routine's seen-level and tutorial tests: from the world view it opens the settlement view of the current territory (command 650, a double-click on empty ground 0x425de4 > 0x434fc5), from the settlement view it goes back to the world view (command 651); the toolbar's Zoom buttons hold 0x434f00 at 0x480fe0 (world list from 0x480c84, record 17 + 0x2c) and 0x481430 (settlement list from 0x4810a4, record 18 + 0x2c; UI .269696); and by the end-of-turn territory refresh 0x441fd2 at 0x44211f, which goes back to the world view when the settlement view (view 1, 0x4420f8) shows a territory 0x577f7c that the local colony now sees below level 3 (F23.6 .241982). Every path runs it in view 0 or 1: the command switch tests the view for 650 and 651, the double-click tests view 0 (0x425e38), 0x441fd2 tests view 1 (0x4420f8), and the two buttons are in the world and settlement lists only, not in the battle list 0x4814f4; so the flip never makes view 3. Draw order: this routine makes no draw of its own (0x430a1d draws nothing); its draws are those of the relayout 0x4253ce in the new view: going to the settlement view (1) the first-generator draws of 0x424d2f > 0x44b0d5 (the picture 0x44aed7 > 0x449bd3 with 0x448f63, 0x4496e9 and the music tick 0x44e7fa > 0x44f5a3; the moving sprites 0x44ac60; the ambience 0x44f431 when the shown territory changed); going to the world view (0) none in 0x424d2f, then the isometric drawing 0x432dfc (0x47faf4 not 0) calls the sound tick 0x44e7fa every fourth run of diamonds, whose music tick 0x44f5a3 makes at most one first-generator draw per call, while the top-down drawing 0x431c82 draws nothing; then, in either view while the stats bar is shown (0x47faf0 = 0), 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 > TerritoryProductionBarsApply 0x42a312 and the same path again through 0x4242c8; both reach 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x435b18-0x435b19
u32[0x47802c] = 1     # view switch in progress: the map-area timer tick 0x4257c9 skips its own work ; 0x435b1b
PointerPictureRemove 0x430a1d()     # lets go of any picture on the pointer without its drop routine ; 0x435b25
u32[0x47fa9c] = u32[0x47fa9c] ^ 1     # view: 0 world <-> 1 settlement ; 0x435b2a
MapAreaLayOutAgainAndRedraw 0x4253ce()     # lays out and draws the new view ; 0x435b31
u32[0x47802c] = 0     # through eax = 0                          ; 0x435b36-0x435b38
frame pop ebp; ret                                               ; 0x435b3d-0x435b3e
```
