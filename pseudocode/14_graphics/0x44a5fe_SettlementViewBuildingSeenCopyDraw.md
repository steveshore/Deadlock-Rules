# 0x44a5fe SettlementViewBuildingSeenCopyDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44a5fe |
| Name | SettlementViewBuildingSeenCopyDraw |
| Range | 0x44a5fe-0x44a66f 113 sha256:029f7a274d63d9067630b9a5eda300b5c1b548b78ec960b1bd9f4a0bfb143076 |
| System | 14 |
| File | 14_graphics/0x44a5fe_SettlementViewBuildingSeenCopyDraw.md |
| Status | written |
| Build order | 5 |
| Tracker | 1643 |
| Rules | UI U5.3 |
| Arguments | stdcall ret 0xc; square:ptr@[ebp+8] (territory square record, territory + 0x140 + 32 x square); x:i32@[ebp+0xc] (x of the square point; x - 100 for a 2 x 2 building); y:i32@[ebp+0x10] (y of the square point) |
| Returns | none |
| Reads | square + 0x19 (u8 remembered race), + 0x1a (u8 remembered type), + 0x1b (i8 remembered labor: the low byte of the labor left, read signed) |
| Writes | local building record at [ebp-0x114] (0x114 bytes, only these fields filled): + 0x2 (u16 flags: 0x2, or 0x22 when the remembered labor is not 0), + 0x4 (u8 type), + 0x6 (u8 picture variant), + 0x14 (u16 labor left, the remembered labor sign-extended) |
| Random | none |
| Calls | 0x449f6e SettlementViewBuildingFrame; 0x44a0a7 SettlementViewBuildingDraw |
| Called by | 0x44a66f SettlementViewDraw |
| Data | none |
| Tests |  |

## What it does

Draws a building as the local player last saw it (UI U5.3 .210768): it fills a building record on the stack from the square's remembered fields, flags 0x2 (materials in, never switched on), type + 0x1a, picture variant + 0x19 and labor left = the sign-extended byte + 0x1b, with flag 0x20 (construction site) when that is not 0, takes its frame from 0x449f6e and draws it with 0x44a0a7 labeled with the remembered type.

## How it is used

0x44a66f calls it in the square pass when the local player's seen level of the territory is below 4 and the square's remembered type + 0x1a is not 0, at x - 100 for a 2 x 2 building; 0x449f6e then needs 0x577f7c to hold the viewed territory for the construction site price.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x114     # record: a local building record of 0x114 bytes at [ebp-0x114]; only + 0x2, + 0x4, + 0x6 and + 0x14 are filled ; 0x44a5fe-0x44a601
ptr square = argument 1     # territory square record (territory + 0x140 + 32 x square) ; 0x44a607
u16[address of record + 0x2] = 2     # record + 0x2: bit 0x2 materials in; bit 0x4 (switched on) never set ; 0x44a60a
u8[address of record + 0x4] = u8[square + 0x1a]     # record + 0x4: remembered type ; 0x44a613-0x44a616
u8[address of record + 0x6] = u8[square + 0x19]     # record + 0x6: remembered race, the picture variant ; 0x44a61c-0x44a61f
u16[address of record + 0x14] = trunc16(sx8(i8[square + 0x1b]))     # record + 0x14: remembered labor, the low byte of the labor left, read signed ; 0x44a625-0x44a629
if u16[address of record + 0x14] != 0, u16[address of record + 0x2] = u16[address of record + 0x2] | 0x20     # construction site ; 0x44a630-0x44a63a
ptr frame_record = SettlementViewBuildingFrame 0x449f6e(address of record)     ; 0x44a642-0x44a658
SettlementViewBuildingDraw 0x44a0a7(argument 2 x, argument 3 y, frame_record, sx8(i8[address of record + 0x4]), address of record)     ; 0x44a65d-0x44a664
frame mov esp, ebp; pop ebp; ret 0xc                             ; 0x44a669-0x44a66c
```
