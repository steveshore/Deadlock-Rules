# 0x44d4b6 TutorialLastMessageShowAgain
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44d4b6 |
| Name | TutorialLastMessageShowAgain |
| Range | 0x44d4b6-0x44d4c6 16 sha256:b28a88e913b47822f1da17abfad9298be28cf82a2691de810f4f6dc69609e7f6 |
| System | 13 |
| File | 13_interface/0x44d4b6_TutorialLastMessageShowAgain.md |
| Status | written |
| Build order | 2 |
| Tracker | 1710 |
| Rules | F37.12 |
| Arguments | cdecl, none |
| Returns | none (eax holds the tutorial flag that TutorialMessageShow returns; no caller is known to use it) |
| Reads | 0x499c2c:i32 last tutorial message record (the record, after its box closed) |
| Writes | none |
| Random | none |
| Calls | 0x44d44d TutorialMessageShow |
| Called by | 0x425a5b MapAreaPointerLeftButtonDown; 0x433b44 ColonistDropOnSettlementSquare; 0x434052 SettlementViewPointerDoubleClick; 0x434649 ColonistsDropOnWorldMapTerritory; 0x434f00 ZoomInOrOutCommand; 0x434fc5 WorldMapViewPointerDoubleClick; 0x435e0a BuildingSetDownClickOnSettlementSquare; 0x447aff BuildUnitDialogCommand; 0x4564a2 UnitOrdersDialogInitialize; 0x456535 UnitOrdersDialogCommand; 0x456b03 BuildingProductionDialogBarWindowProcedure; 0x457318 BuildingProductionDialogCommand; 0x45af0f ResearchDialogCommand; 0x45c074 SelectBuildingDialogCommand; 0x45c497 SelectBuildingDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Shows the last tutorial message (step-table record 0x499c2c) again in Oolan's Advice through TutorialMessageShow 0x44d44d, which shows nothing when no tutorial runs.

## How it is used

Called when the tutorial refuses a player action (a press on the satellite view, a double-click on a unit or square that the current step does not allow, Cancel in a dialog, a wrong building or unit pick, and so on); the callers test the tutorial flag or step themselves.

## Pseudocode

```
frame push ebp; mov ebp, esp                                  ; 0x44d4b6-0x44d4b7
TutorialMessageShow 0x44d44d(u32[0x499c2c])     # last tutorial message record; the result is not used ; 0x44d4b9-0x44d4bf
frame pop ebp; ret                                            ; 0x44d4c4-0x44d4c5
```
