# 0x44a494 SettlementViewBuildingReplayDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44a494 |
| Name | SettlementViewBuildingReplayDraw |
| Range | 0x44a494-0x44a5fe 362 sha256:a1c9537cd68eaa117282dbe9a6a6e1c67828fc639402aa77b01232d0bb2c98c6 |
| System | 14 |
| File | 14_graphics/0x44a494_SettlementViewBuildingReplayDraw.md |
| Status | written |
| Build order | 5 |
| Tracker | 1642 |
| Rules | UI U5.3 |
| Arguments | stdcall ret 0xc; square:ptr@[ebp+8] (territory square record, territory + 0x140 + 32 x square); x:i32@[ebp+0xc] (x of the square point; x - 100 for a 2 x 2 building); y:i32@[ebp+0x10] (y of the square point) |
| Returns | none |
| Reads | square + 0x18 (i8 battle copy: building type), + 0x19 (i8 race, the picture variant), and through 0x42f731 + 0 (i8 column), + 1 (i8 row); 0x480b10:u32 Show Flat Buildings option (0 off); 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4; 14 defense); 0x4979ad:i8 building table byte 9 size; 0x4979a8:i16 building table value + 4 picture group; 0x479470:ptr sprite group table, 12-byte entries, + 0 the group's frame list (UI U10.1); 0x489f3c:frame record of the flat building picture, group 2 frame 0 (its address is used); 0x489f4c:frame record of the flat 2 x 2 building picture, group 2 frame 1 (its address is used); the chosen frame record + 0x4 (u16 width), + 0x6 (u16 height), + 0x8 (u32 pixels) |
| Writes | local building record at [ebp-0x118] (0x118 bytes, only two fields filled): + 0x2 (u16 flags: 0x20 construction site when the battle state gives a site group, else 0), + 0x4 (u8 type: 0xff for a defense unit, else the building type) |
| Random | none |
| Calls | 0x42f731 SettlementViewBuildingReplayStateGet; 0x44a0a7 SettlementViewBuildingDraw |
| Called by | 0x44a66f SettlementViewDraw |
| Data | buildings.csv; sprite_groups.json#groups; sprite_groups.json#group_table |
| Tests |  |

## What it does

Draws the building of one square during a battle replay from its battle state s = 0x42f731(square) (UI U5.3 .211136): with g = s >> 1 (rounded down) and standing = s & 1, Show Flat Buildings (not for a defense with g = 0) gives the flat frame 0x489f3c or 0x489f4c (2 x 2 building); a construction site (g not 0 and not -1) gives frame 0 of group g while standing, else of group 99 (100 for a 2 x 2 building); any other building gives group building table 16-bit value + 4 + the square's race byte, frame 1 for a standing defense unit, 0 for a standing defense building or other standing building, 18 for a fallen defense and 10 for any other fallen building, frame 0 when that frame has no pixels or no size. It then draws it through 0x44a0a7 with a record whose flags say construction site when g is a site group and whose type is -1 (no label) for a defense unit.

## How it is used

0x44a66f calls it in the square pass while a replay runs (0x478f44) for each square whose battle copy type + 0x18 is not 0, at x - 100 for a 2 x 2 building.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x118; push ebx; push esi; push edi     # record: a local building record of 0x118 bytes at [ebp-0x118]; only + 0x2 and + 0x4 are filled ; 0x44a494-0x44a49f
ptr square = argument 1     # territory square record (territory + 0x140 + 32 x square) ; 0x44a4a0
i32 type = sx8(i8[square + 0x18])     # battle copy: building type ; 0x44a4a3
i32 state = SettlementViewBuildingReplayStateGet 0x42f731(square)     # battle state of the square's building: -2 none (or no battle), else the battle building's 16-bit value + 0xa (twice the construction site group, 0 finished, -2 a defense that is not a unit) made odd while its damage is below its hit points, or 1 / 0 for a living / dead defense unit at the cell ; 0x44a4a7-0x44a4a8
u32 standing = state & 1                                         ; 0x44a4ad-0x44a4af
i32 site_group = state >> 1     # signed, rounds toward minus infinity: -1 for -2 and -1 ; 0x44a4b2
i32 size = sx8(i8[0x4979ad + type * 40])     # building table byte 9 size ; 0x44a4b4-0x44a4bf
u32 flat = u32[0x480b10]     # Show Flat Buildings option ; 0x44a4c2
if sx8(i8[0x4979ab + type * 40]) == 14 and site_group == 0, flat = 0     # building table byte 7 family 14 (defense): never flat ; 0x44a4c8-0x44a4dc
if flat != 0     # ptr frame_record is set on every branch below ; 0x44a4de-0x44a4e0
{
    if size == 2, ptr frame_record = 0x489f4c     # flat building group 2 frame 1 (2 x 2 building) ; 0x44a4e2-0x44a4ed
    else frame_record = 0x489f3c     # flat building group 2 frame 0 ; 0x44a4f2-0x44a4f7
}
else if site_group != 0 and site_group != -1     # a construction site in the battle ; 0x44a4fc-0x44a503
{
    if standing != 0, frame_record = u32[0x479470 + site_group * 12]     # sprite group table: frame 0 of the site group ; 0x44a505-0x44a513
    else
    {
        i32 group = 99     # the bare site picture (materials not in) ; 0x44a518
        if size != 1, group = group + 1     # 100 for a 2 x 2 building ; 0x44a51d-0x44a523
        frame_record = u32[0x479470 + group * 12]     # frame 0 ; 0x44a524-0x44a52e
    }
}
else
{
    if sx8(i8[0x4979ab + type * 40]) == 14     # defense ; 0x44a530-0x44a53e
    {
        if standing != 0                                         ; 0x44a540-0x44a542
        {
            i32 frame_number = 0                                 ; 0x44a544
            if site_group == 0, frame_number = frame_number + 1     # a defense unit: frame 1; a defense battle building (-1): frame 0 ; 0x44a546-0x44a54b
        }
        else i32 frame_number = 18                                   ; 0x44a54d-0x44a552
    }
    else
    {
        i32 number = 0                                           ; 0x44a554
        if standing == 0, number = number + 10     # destroyed: frame 10 ; 0x44a556-0x44a55a
        i32 frame_number = number                                 ; 0x44a55d
    }
    i32 group = sx16(i16[0x4979a8 + type * 40]) + sx8(i8[square + 0x19])     # building table 16-bit value + 4 picture group + the race byte of the square ; 0x44a55f-0x44a570
    frame_record = u32[0x479470 + group * 12] + (frame_number << 4)     # 16-byte frame records; shift wraps ; 0x44a572-0x44a581
    if u32[frame_record + 0x8] == 0 or (u16[frame_record + 0x4] == 0 and u16[frame_record + 0x6] == 0)     # no pixels, or width and height both 0 ; 0x44a583-0x44a595
    {
        frame_record = u32[0x479470 + group * 12]     # frame 0 of the group instead ; 0x44a597-0x44a59a
    }
}
if site_group == 0 or site_group == -1, u16[address of record + 0x2] = 0     # record + 0x2 ; 0x44a5a1-0x44a5b3
else u16[address of record + 0x2] = 0x20     # labeled 'Construction Site' when flat ; 0x44a5b5
if sx8(i8[0x4979ab + type * 40]) == 14 and site_group == 0, u8[address of record + 0x4] = 0xff     # record + 0x4: -1, no label for a defense unit ; 0x44a5be-0x44a5d9
else u8[address of record + 0x4] = trunc8(type)                                  ; 0x44a5db
SettlementViewBuildingDraw 0x44a0a7(argument 2 x, argument 3 y, frame_record, type, address of record)     ; 0x44a5e1-0x44a5f0
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc  ; 0x44a5f5-0x44a5fb
```
