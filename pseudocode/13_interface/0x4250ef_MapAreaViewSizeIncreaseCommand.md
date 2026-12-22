# 0x4250ef MapAreaViewSizeIncreaseCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4250ef |
| Name | MapAreaViewSizeIncreaseCommand |
| Range | 0x4250ef-0x425111 34 sha256:e98607c8f9981848b6057f04a1017adb023eb594eed0a35ccb5b03a84c6bbf56 |
| System | 13 |
| File | 13_interface/0x4250ef_MapAreaViewSizeIncreaseCommand.md |
| Status | written |
| Build order | 19 |
| Tracker | 821 |
| Rules | F37.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle replay); 0x478020:i32 view size in quarters of the map area (2 to 4, starts at 4 = the whole area; the view uses area x size / 4 across and down, UI .58772) |
| Writes | 0x478020:i32 view size in quarters of the map area (raised by 1 when below 4) |
| Random | none |
| Calls | 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Page Up (command 406): outside the battle view it raises the view size 0x478020 by one quarter of the map area when it is below 4 (signed test) and then lays the map area out again and redraws it (MapAreaLayOutAgainAndRedraw 0x4253ce), also when the size was already 4 and nothing changed; in the battle view (2) it does nothing.

## How it is used

Called only by the command switch 0x444b09 for command 406 at 0x4450d5 (key Page Up, no menu item). Draw order: this routine makes no draw of its own; its draws are those of the relayout 0x4253ce in the view shown (0 or 1), on every press, at the limit too: in the settlement view (1) the first-generator draws of 0x424d2f > 0x44b0d5 (the picture 0x44aed7 > 0x449bd3 with 0x448f63, 0x4496e9 and the music tick 0x44e7fa > 0x44f5a3; the moving sprites 0x44ac60; the ambience 0x44f431 only when the shown territory changed); in the world view (0) none in 0x424d2f, then the isometric drawing 0x432dfc (0x47faf4 not 0) calls the sound tick 0x44e7fa every fourth run of diamonds, whose music tick 0x44f5a3 makes at most one first-generator draw per call, while the top-down drawing 0x431c82 draws nothing; then, in either view while the stats bar is shown (0x47faf0 = 0), 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 > TerritoryProductionBarsApply 0x42a312 and the same path again through 0x4242c8; both reach 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4250ef-0x4250f0
if u32[0x47fa9c] != 2     # view: 0 world, 1 settlement, 2 battle replay; the battle view leaves at once ; 0x4250f2-0x4250f9
    if i32[0x478020] < 4 (signed)     # view size in quarters of the map area, 2 to 4 ; 0x4250fb-0x425102
        i32[0x478020] = i32[0x478020] + 1                        ; 0x425104
    end
    MapAreaLayOutAgainAndRedraw 0x4253ce()     # runs at the limit 4 too, with the size unchanged ; 0x42510a
end
frame pop ebp; ret                                               ; 0x42510f-0x425110
```
