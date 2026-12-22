# 0x433884 TerritoryMoraleDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x433884 |
| Name | TerritoryMoraleDialogOpen |
| Range | 0x433884-0x43391d 153 sha256:28fffa3e4324ecb00d830e8066a0a71405ddff41c6faa5031001f8ae2d369a56 |
| System | 13 |
| File | 13_interface/0x433884_TerritoryMoraleDialogOpen.md |
| Status | written |
| Build order | 1 |
| Tracker | 1097 |
| Rules | F37.9 |
| Arguments | cdecl, no arguments |
| Returns | none (eax holds the last call's result) |
| Reads | 0x478014:i32 current territory number; 0x4f241e:address territory records, 0x6ce bytes each (+0x21 u8 terrain, 0 ocean; +0x30 u16 population; +0x66 + player i8 seen level of each player); 0x4dd920:u32 local player number; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a160c:ptr text "You may only view the morale of settlements that you own."; 0x4a1610:ptr text "Territories must have population before they have morale."; 0x481b6c: picture record passed as the fifth argument of the message box 0x45a5fc (not read here); 0x499c20:u32 tutorial runs |
| Writes | 0x499c30:u32 tutorial step action done (1, in the tutorial only) |
| Random | none |
| Calls | 0x465ab5; 0x45a5fc MessageBoxShow |
| Called by | ptr@0x480f20; ptr@0x481340 |
| Data | dialogs.json |
| Tests |  |

## What it does

The View Territory Morale button (spec F37.9 .407192): for the current territory, when it is ocean (terrain 0) or has no population, Oolan's Advice says it must have population; else when the local colony's seen level of it is not 4, Oolan's Advice says only your own settlements; else the Territory Morale dialog 18300 opens (procedure 0x4336f6, the territory record as its parameter). Afterwards, in the tutorial, it sets the tutorial step action flag 0x499c30, whichever of the three happened.

## How it is used

Reached through the pointers at 0x480f20 and 0x481340 (the View Territory Morale button, which the UI doc's toolbar table .46905 puts at 0 in the world view and 30 in the settlement view).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x433884-0x433885
ptr territory = u32[0x478014] current territory number * 0x6ce + 0x4f241e     # territory record; product signed, lower 32 bits kept ; 0x433887-0x433891
if u8[territory + 0x21] terrain == 0 or u16[territory + 0x30] population == 0     # ocean, or no population ; 0x433897-0x4338a2
    MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a1610] "Territories must have population before they have morale.", 4, 0, 0x481b6c)     # buttons 4, advice 0, picture record 0x481b6c ; 0x4338ee-0x433903
else
    i32 seen_level = sx8(i8[territory + u32[0x4dd920] local player + 0x66])     # the local colony's seen level of the territory ; 0x4338a4-0x4338aa
    if seen_level == 4     # the local colony's own   ; 0x4338af-0x4338b2
        DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program handle, 0x477c, u32[0x4dd8c4] main window, 0x4336f6, territory)     # Territory Morale dialog 18300, procedure 0x4336f6, territory record as its parameter ; 0x4338b4-0x4338d0
    else
        MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a160c] "You may only view the morale of settlements that you own.", 4, 0, 0x481b6c) ; 0x4338d2-0x4338ec
    end
end
if u32[0x499c20] tutorial runs != 0                          ; 0x433908-0x43390f
    u32[0x499c30] tutorial step action done = 1              ; 0x433911
end
frame pop ebp; ret                                           ; 0x43391b-0x43391c
```
