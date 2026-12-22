# 0x44a026 SettlementViewBuildingEnergyShortageIconDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44a026 |
| Name | SettlementViewBuildingEnergyShortageIconDraw |
| Range | 0x44a026-0x44a0a7 129 sha256:1b8d617c855f3ca9ebda990dfc8382346232ab25e2ecc5931828764da836dace |
| System | 14 |
| File | 14_graphics/0x44a026_SettlementViewBuildingEnergyShortageIconDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1637 |
| Rules | UI U5.3 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (x of the building's square point); y:i32@[ebp+0xc] (y of the square point); building:ptr@[ebp+0x10] (building record, 0 draws nothing) |
| Returns | none |
| Reads | 0x4f2453:i8 territory energy % (territory records 0x4f241e + 0x35, 0x6ce bytes each); 0x4979b0:u8 building table + 0xc energy upkeep, low byte (40-byte records from 0x4979a4); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4); 0x4826fc frame record of group 19 Status icons frame 3 (+ 0x4 i16 width, + 0x6 i16 height, + 0x8 ptr pixels); building + 0x2 (u8 flags, bit 0x4 switched on), + 0x4 (i8 type), + 0x8 (i16 territory number) |
| Writes | the current drawing surface (through 0x43a60f) |
| Random | none |
| Calls | 0x43a60f ScreenPictureCopyInClipped |
| Called by | 0x44a66f SettlementViewDraw |
| Data | buildings.csv; sprite_groups.json#groups |
| Tests |  |

## What it does

Draws the energy shortage icon (group 19 frame 3, frame record 0x4826fc) over a building when the building is given, switched on (flag bit 0x4), uses energy (building table + 0xc low byte not 0) and its territory's energy % (+ 0x35, signed) is below 100: copied with pixel 0 transparent at (x + 45, y + 20), x + 0 for a 2 x 2 building, without adding the frame's hot spot.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x44a026-0x44a029
ptr building = argument 3                                        ; 0x44a02a
i32 y = argument 2                                               ; 0x44a02d
i32 x = argument 1                                               ; 0x44a030
if building == 0, return     # jumps to the frame exit           ; 0x44a033-0x44a035
if (u8[building + 0x2] & 4) == 0, return     # switched off      ; 0x44a037-0x44a03b
if sx8(i8[0x4f2453 + sx16(i16[building + 0x8]) * 0x6ce]) >= 100 (signed), return     # territory energy % (territory records 0x4f241e + 0x35); index x 0x367 (signed, lower 32 bits kept) x 2 ; 0x44a03d-0x44a052
if u8[0x4979b0 + sx8(i8[building + 0x4]) * 40] == 0, return     # building table + 0xc energy upkeep, low byte: uses no energy ; 0x44a054-0x44a063
x = x + 45                                                       ; 0x44a065
y = y + 20                                                       ; 0x44a068
if sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40]) == 2, x = x - 45     # building table byte 9 size: two squares wide ; 0x44a06b-0x44a07f
ptr icon = 0x4826fc     # frame record: group 19 Status icons, frame 3 ; 0x44a082
ScreenPictureCopyInClipped 0x43a60f(u32[icon + 0x8] pixels, x, y, sx16(i16[icon + 0x4]) width, sx16(i16[icon + 0x6]) height, sx16(i16[icon + 0x4]) row length, 0 pixel 0 transparent)     # the frame's hot spot (+0, +2) is not added ; 0x44a087-0x44a09d
frame pop ebx; pop ebp; ret 0xc                                  ; 0x44a0a2-0x44a0a4
```
