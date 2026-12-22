# 0x444853 ResearchCompleteCheat
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x444853 |
| Name | ResearchCompleteCheat |
| Range | 0x444853-0x444894 65 sha256:3002608168067695cafe3c4e1bd4a50eb140ff87b1eecdabe67a0651cddceead |
| System | 13 |
| File | 13_interface/0x444853_ResearchCompleteCheat.md |
| Status | written |
| Build order | 19 |
| Tracker | 1476 |
| Rules | F37.8; UI U6.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa78:ptr local player record (+ 0x3a i8 current research, 0 none); 0x4dd920:u32 local player number; 0x498be4:technology table + 0 known-by-player bits (40-byte records; the address is used as a number) |
| Writes | local player record + 0x3a (u8 current research, set to the pick); TechnologyLearn 0x44de3b writes the technology table's known and visible bits |
| Random | none |
| Calls | 0x44de3b TechnologyLearn; 0x44ddb9 ResearchAutomaticPick; 0x425361 StatsBarResearchRedraw |
| Called by | 0x444a4a CheatCodeCommand; 0x444b09 MainWindowCommand |
| Data | menus_keys.json#command_codes; technologies.csv |
| Tests |  |

## What it does

The GHOTI command code: learns the local player's current research at once (TechnologyLearn 0x44de3b with the technology record 0x498be4 + 40 x the current research (player + 0x3a); with nothing being researched that is the empty slot 0), then stores the automatic pick (ResearchAutomaticPick 0x44ddb9: the first open technology, Time Dilation, or 0) as the current research itself, without command 32, and redraws the stats bar's Research part (0x425361).

## How it is used

Called by the Command Code Input opener 0x444a4a for result 2 (at 0x444ab3) and by the menu command switch 0x444b09 for command 963 (at 0x445121), which no key or menu item sends (spec F37.8 .406075). Draws: it draws no random number, nor do TechnologyLearn 0x44de3b and ResearchAutomaticPick 0x44ddb9; through StatsBarResearchRedraw 0x425361 > StatsBarResearchDraw 0x4242c8 > ColonySummaryBuild 0x43f4b5 > 0x43f3b8 ColonySummaryAddTerritory it reaches TerritoryProductionBarsApply 0x42a312 only as a forecast (second argument 0), which skips its only draw, the Art roll at 0x42a497 (RandomBelowLimit 0x440678, second generator; skipped at 0x42a47c), so that path draws no random number.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x444853-0x444854
i32 technology = sx8(i8[u32[0x47fa78] + 0x3a])     # local player record + 0x3a current research, 0 when none ; 0x444856-0x44485b
ptr technology_record = technology * 40 + 0x498be4     # technology table, 40-byte records; (technology << 3) * 5, wraps ; 0x44485f-0x444865
TechnologyLearn 0x44de3b(u32[0x4dd920], technology_record)     # local player number; slot 0 when nothing is researched ; 0x44486b-0x444872
i32 next = ResearchAutomaticPick 0x44ddb9(u32[0x47fa78], 0)     # first open technology, 35 Time Dilation, or 0 ; 0x444877-0x44487f
u8[u32[0x47fa78] + 0x3a] = trunc8(next)     # stored as the current research directly, no command 32 ; 0x444884-0x44488a
StatsBarResearchRedraw 0x425361()                                ; 0x44488d
frame pop ebp; ret                                               ; 0x444892-0x444893
```
