# 0x44267d WorldOrSettlementViewToolbarAndSpriteSetLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44267d |
| Name | WorldOrSettlementViewToolbarAndSpriteSetLoad |
| Range | 0x44267d-0x44269b 30 sha256:54cd776ecdc12669dce8d00f1f9bc397e0155871be96f2dd7079fbc81aca1bab |
| System | 13 |
| File | 13_interface/0x44267d_WorldOrSettlementViewToolbarAndSpriteSetLoad.md |
| Status | written |
| Build order | 8 |
| Tracker | 1416;199 |
| Rules | UI U2.2 |
| Arguments | cdecl; none |
| Returns | none (no caller reads eax) |
| Reads | 0x47fa9c:u32 view (0 world, 1 settlement, 2 battle) |
| Writes | none |
| Random | none |
| Calls | 0x43be42 ToolbarListAndSpriteSetLoadForView |
| Called by | 0x44279a MainWindowGameScreenSetUpAtPlayStart; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

Loads the toolbar list and the sprite set of the settlement view when that view is shown, else those of the world view (also for the battle view).

## How it is used

The main routine calls it in every turn (0x443276, before orders are given), and 0x44279a when play begins for a new or loaded game (0x4427e0, only when both child windows exist).

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x44267d-0x44267e
if u32[0x47fa9c] view == 1     # the settlement view ; 0x442680-0x442687
    ToolbarListAndSpriteSetLoadForView 0x43be42(2)     # 2 = the settlement view's list and sprites ; 0x442689-0x44268b
    frame pop ebp; ret ; 0x442690-0x442691
else
    # the world view 0, and also the battle view 2
    ToolbarListAndSpriteSetLoadForView 0x43be42(1)     # 1 = the world view's list and sprites ; 0x442692-0x442694
    frame pop ebp; ret ; 0x442699-0x44269a
end
```
