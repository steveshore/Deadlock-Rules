# 0x4250d5 StatsBarShowToggleCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4250d5 |
| Name | StatsBarShowToggleCommand |
| Range | 0x4250d5-0x4250ef 26 sha256:e2e56c20e4f8636e1de500b4dfa18d382a72a0c1c7fc3797205ca7016dd249f1 |
| System | 13 |
| File | 13_interface/0x4250d5_StatsBarShowToggleCommand.md |
| Status | written |
| Build order | 19 |
| Tracker | 820 |
| Rules | F37.1 + F37.2; F29.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle replay); 0x47faf0:u32 View Stats Bar setting (0 shown, 1 hidden; 2 during a battle replay; kept in DEADLOCK.PRF + 0x10) |
| Writes | 0x47faf0:u32 View Stats Bar setting (bit 0 flipped: 0 shown <-> 1 hidden) |
| Random | none |
| Calls | 0x4253ce MapAreaLayOutAgainAndRedraw |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

View Stats Bar (Space, command 405): outside the battle view it flips the View Stats Bar setting 0x47faf0 between 0 (shown) and 1 (hidden) and lays the map area out again and redraws it (MapAreaLayOutAgainAndRedraw 0x4253ce); in the battle view (2) it does nothing.

## How it is used

Called only by the command switch 0x444b09 for command 405 at 0x4450cb (menu Map: View Stats Bar, key Space; the item is grayed during a battle replay, F37.2 .394230). Draw order: this routine makes no draw of its own; its draws are those of the relayout 0x4253ce in the view shown (0 or 1): in the settlement view (1) the first-generator draws of 0x424d2f > 0x44b0d5 (the picture 0x44aed7 > 0x449bd3 with 0x448f63, 0x4496e9 and the music tick 0x44e7fa > 0x44f5a3; the moving sprites 0x44ac60; the ambience 0x44f431 only when the shown territory changed); in the world view (0) none in 0x424d2f, then the isometric drawing 0x432dfc (0x47faf4 not 0) calls the sound tick 0x44e7fa every fourth run of diamonds, whose music tick 0x44f5a3 makes at most one first-generator draw per call, while the top-down drawing 0x431c82 draws nothing; then, in either view only when this press has just shown the stats bar (0x47faf0 now 0), 0x4247b3 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 > TerritoryProductionBarsApply 0x42a312 and the same path again through 0x4242c8; both reach 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4250d5-0x4250d6
if u32[0x47fa9c] != 2     # view: 0 world, 1 settlement, 2 battle replay; the battle view leaves at once ; 0x4250d8-0x4250df
    u32[0x47faf0] = u32[0x47faf0] ^ 1     # View Stats Bar setting: 0 shown, 1 hidden ; 0x4250e1
    MapAreaLayOutAgainAndRedraw 0x4253ce()     # lays the map area out again with or without the stats bar ; 0x4250e8
end
frame pop ebp; ret                                               ; 0x4250ed-0x4250ee
```
