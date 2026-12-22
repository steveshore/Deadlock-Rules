# 0x430b24 UnitIconFrameRecord
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430b24 |
| Name | UnitIconFrameRecord |
| Range | 0x430b24-0x430b7a 86 sha256:6a79dc84251cff1b0d470ae748a34cc77651f14e2e47bce2dd0eaa8a1d1ad915 |
| System | 13 |
| File | 13_interface/0x430b24_UnitIconFrameRecord.md |
| Status | written |
| Build order | 0 |
| Tracker | 1045 |
| Rules | UI U4.4; UI U10.1 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number of the unit's owner, read only when the class is not 9); unit_type:i32@[ebp+0xc] (unit type, unit table record number) |
| Returns | ptr@eax the frame record of the unit type's world icon (16 bytes: i16 x offset, i16 y offset, i16 width, i16 height, ptr pixels) |
| Reads | 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540, by unit type); 0x498548:i16 unit table word 8 icon group (the world icon's sprite group); 0x49854a:i8 unit table byte 10 icon frame; 0x4ed50e:i8 player records + 2 race (606-byte records from 0x4ed50c, by player number); 0x479470:ptr sprite group table, 12-byte entries by group, + 0 the group's frame list (16-byte frame records) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x430bd4 UnitIconWithRankBadgeDraw; 0x434bed WorldMapViewPointerLeftButtonDown; 0x456c74 UnitTypeListRowDraw; 0x4586fe StatisticsDialogListRowDraw |
| Data | units.csv; sprite_groups.json#groups |
| Tests |  |

## What it does

Gives the frame record of a unit type's icon: the frame list of sprite group (unit table icon group + the owner's race, the race taken as 0 when the unit class is 9, a warhead) plus 16 x the unit table icon frame. The player product is signed with the lower 32 bits kept; neither argument is range-checked.

## How it is used

The world icon 0x430bd4, the world press 0x434bed and the Statistics row 0x4586fe pass a unit's owner and type; the unit list row 0x456c74 passes the local player's number and a type it has checked to be 1 to 24.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x430b24-0x430b25
i32 unit_type = argument 2     # unit table record number   ; 0x430b27
if sx8(i8[0x49854b + unit_type * 24]) == 9     # unit table byte 11 class 9, a warhead: no race is added ; 0x430b2a-0x430b38
    i32 race = 0                                             ; 0x430b3a-0x430b3c
else
    race = sx8(i8[0x4ed50e + argument 1 * 0x12f * 2])     # player records + 2 race of the player in argument 1 (606-byte records; product signed, lower 32 bits kept) ; 0x430b3e-0x430b45
end
i32 icon_group = sx16(i16[0x498548 + unit_type * 24])     # unit table word 8, the world icon's sprite group ; 0x430b4d-0x430b50
i32 icon_frame = sx8(i8[0x49854a + unit_type * 24])     # unit table byte 10, the frame in that group ; 0x430b58-0x430b5b
ptr frame_record = u32[0x479470 + (race + icon_group) * 12] + (icon_frame << 4)     # frame list of group (icon group + race), 12-byte group entries; 16-byte frame records ; 0x430b63-0x430b72
return frame_record                                          ; 0x430b74
frame pop ebp; ret 8                                         ; 0x430b76-0x430b77
```
