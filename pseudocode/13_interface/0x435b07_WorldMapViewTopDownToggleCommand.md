# 0x435b07 WorldMapViewTopDownToggleCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435b07 |
| Name | WorldMapViewTopDownToggleCommand |
| Range | 0x435b07-0x435b18 17 sha256:188bcc3dab82496b02b5d3545b1cbdb77bee137b80d32b6769072376ad55356b |
| System | 13 |
| File | 13_interface/0x435b07_WorldMapViewTopDownToggleCommand.md |
| Status | written |
| Build order | 19 |
| Tracker | 1139 |
| Rules | F37.1 + F37.2; F29.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47faf4:u32 world map style switch (1 isometric 0x432dfc, the default; 0 top-down 0x431c82; kept in DEADLOCK.PRF + 0x11) |
| Writes | 0x47faf4:u32 world map style switch (bit 0 flipped: 1 isometric <-> 0 top-down) |
| Random | none |
| Calls | 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Top-down World (F7, command 995): flips the world map style 0x47faf4 between isometric (1) and top-down (0) and lays the map area out again and redraws it (MapAreaLayOutAgainAndRedraw 0x4253ce), with no test of the view.

## How it is used

Called only by the command switch 0x444b09 for command 995 at 0x4450e9 (menu Map: Top-down World, key F7; the item is grayed during a battle replay, F37.2 .394230, so it runs in the world or the settlement view). Draw order: this routine makes no draw of its own; its draws are those of the relayout 0x4253ce in the view shown: in the world view (0) none in 0x424d2f, then the isometric drawing 0x432dfc, used when the flip has just set 0x47faf4 to 1, calls the sound tick 0x44e7fa every fourth run of diamonds, whose music tick 0x44f5a3 makes at most one first-generator draw per call, while the top-down drawing 0x431c82 (0x47faf4 now 0) draws nothing; in the settlement view (1) the first-generator draws of 0x424d2f > 0x44b0d5 (the picture 0x44aed7 > 0x449bd3 with 0x448f63, 0x4496e9 and the music tick 0x44e7fa > 0x44f5a3; the moving sprites 0x44ac60; the ambience 0x44f431 only when the shown territory changed); then, in either view while the stats bar is shown (0x47faf0 = 0), 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 > TerritoryProductionBarsApply 0x42a312 and the same path again through 0x4242c8; both reach 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x435b07-0x435b08
u32[0x47faf4] = u32[0x47faf4] ^ 1     # world map style: 1 isometric (the default), 0 top-down; no test of the view ; 0x435b0a
MapAreaLayOutAgainAndRedraw 0x4253ce()                              ; 0x435b11
frame pop ebp; ret                                               ; 0x435b16-0x435b17
```
