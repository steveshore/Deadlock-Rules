# 0x438944 WorldBuildMessagePumpAndQuitCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x438944 |
| Name | WorldBuildMessagePumpAndQuitCheck |
| Range | 0x438944-0x438960 28 sha256:219ed37cb79b541c6139691d8e87c40bde3e328f4a1c8af03e90ade3cd7254c7 |
| System | 13 |
| File | 13_interface/0x438944_WorldBuildMessagePumpAndQuitCheck.md |
| Status | written |
| Build order | 3 |
| Tracker | 1210 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when the quit flag is set; 0 when it is not |
| Reads | 0x4dd918:u32 quit flag |
| Writes | none |
| Random | none |
| Calls | 0x4411b8 WaitLoopMessagePump |
| Called by | 0x438ed2 WorldTerritoriesGrowOverFreeBlocks; 0x439469 WorldTerrainAndOceansRoll; 0x4395c0 WorldUnassignedBlocksToTerritoryZero; 0x439737 WorldBuild; 0x43e0b1 WorldPictureGroundPatchesMake; 0x43e296 WorldPictureHeightMapMake; 0x43e5b1 WorldPictureRiversMake; 0x43ea14 WorldPictureShadesMake |
| Data | none |
| Tests | T3-0x438944-01 |

## What it does

Handles at most one waiting window message (0x4411b8) and returns 1 when the quit flag is set, else 0.

## How it is used

The world build and the steps of the world picture call it inside their loops and stop when it returns 1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x438944-0x438945
WaitLoopMessagePump 0x4411b8()     # handles at most one waiting window message; its result is not read ; 0x438947
if u32[0x4dd918] quit_flag != 0                              ; 0x43894c-0x438953
    return 1                                                 ; 0x438955
    frame pop ebp; ret                                       ; 0x43895a-0x43895b
end
return 0                                                     ; 0x43895c
frame pop ebp; ret                                           ; 0x43895e-0x43895f
```
