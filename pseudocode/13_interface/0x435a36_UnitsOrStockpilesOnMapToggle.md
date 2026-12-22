# 0x435a36 UnitsOrStockpilesOnMapToggle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435a36 |
| Name | UnitsOrStockpilesOnMapToggle |
| Range | 0x435a36-0x435a47 17 sha256:698c68e7794c3685e4b3f63bfd00ca116a2c7c7f82a5264f2b85f02264449a2c |
| System | 13 |
| File | 13_interface/0x435a36_UnitsOrStockpilesOnMapToggle.md |
| Status | written |
| Build order | 10 |
| Tracker | 1135 |
| Rules | F37.6 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fa98:u32 stockpile display switch (0 units, 1 stockpiles) |
| Writes | 0x47fa98:u32 stockpile display switch |
| Random | none |
| Calls | 0x425168 MapAreaRedraw |
| Called by | ptr@0x480f80 |
| Data | none |
| Tests |  |

## What it does

Toggle Units/Stockpiles on Map (toolbar button): flips the stockpile display switch 0x47fa98 between units (0) and stockpiles (1) and redraws the map (0x425168), with no test of the view and no refresh of the satellite map.

## How it is used

Reached only through its pointer in the toolbar button table at 0x480f80 (button id 99; spec .401529); the start of each turn's orders step sets the switch back to units (0x44c899).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x435a36-0x435a37
u32[0x47fa98] = u32[0x47fa98] ^ 1     # stockpile display switch: 0 units, 1 stockpiles; no test of the view ; 0x435a39
MapAreaRedraw 0x425168()                                         ; 0x435a40
frame pop ebp; ret                                               ; 0x435a45-0x435a46
```
