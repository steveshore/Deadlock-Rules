# 0x425111 MapAreaViewSizeDecreaseCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x425111 |
| Name | MapAreaViewSizeDecreaseCommand |
| Range | 0x425111-0x425133 34 sha256:0d510dcf3af97c6bb1551b191c93ee674c7487e82780397ee2361cdbbd285b50 |
| System | 13 |
| File | 13_interface/0x425111_MapAreaViewSizeDecreaseCommand.md |
| Status | written |
| Build order | 19 |
| Tracker | 822 |
| Rules | F37.1 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle replay); 0x478020:i32 view size in quarters of the map area (2 to 4, starts at 4 = the whole area; the view uses area x size / 4 across and down, UI .58772) |
| Writes | 0x478020:i32 view size in quarters of the map area (lowered by 1 when above 2) |
| Random | none |
| Calls | 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Page Down (command 407): outside the battle view it lowers the view size 0x478020 by one quarter of the map area when it is above 2 (signed test) and then lays the map area out again and redraws it (MapAreaLayOutAgainAndRedraw 0x4253ce), also when the size was already 2 and nothing changed; in the battle view (2) it does nothing.

## How it is used

Called only by the command switch 0x444b09 for command 407 at 0x4450df (key Page Down, no menu item). Draw order: this routine makes no draw of its own; its draws are those of the relayout 0x4253ce in the view shown (0 or 1), on every press, at the limit too: in the settlement view (1) the first-generator draws of 0x424d2f > 0x44b0d5 (the picture 0x44aed7 > 0x449bd3 with 0x448f63, 0x4496e9 and the music tick 0x44e7fa > 0x44f5a3; the moving sprites 0x44ac60; the ambience 0x44f431 only when the shown territory changed); in the world view (0) none in 0x424d2f, then the isometric drawing 0x432dfc (0x47faf4 not 0) calls the sound tick 0x44e7fa every fourth run of diamonds, whose music tick 0x44f5a3 makes at most one first-generator draw per call, while the top-down drawing 0x431c82 draws nothing; then, in either view while the stats bar is shown (0x47faf0 = 0), 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 > TerritoryProductionBarsApply 0x42a312 and the same path again through 0x4242c8; both reach 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x425111-0x425112
if u32[0x47fa9c] != 2     # view: 0 world, 1 settlement, 2 battle replay; the battle view leaves at once ; 0x425114-0x42511b
    if i32[0x478020] > 2 (signed)     # view size in quarters of the map area, 2 to 4 ; 0x42511d-0x425124
        i32[0x478020] = i32[0x478020] - 1                        ; 0x425126
    end
    MapAreaLayOutAgainAndRedraw 0x4253ce()     # runs at the limit 2 too, with the size unchanged ; 0x42512c
end
frame pop ebp; ret                                               ; 0x425131-0x425132
```
