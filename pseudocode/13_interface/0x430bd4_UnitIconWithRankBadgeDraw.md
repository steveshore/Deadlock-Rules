# 0x430bd4 UnitIconWithRankBadgeDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x430bd4 |
| Name | UnitIconWithRankBadgeDraw |
| Range | 0x430bd4-0x430c82 174 sha256:497d45f4002ee1864b3dcfd5b922746d134557e7ce1bd13a64a10b51873be953 |
| System | 13 |
| File | 13_interface/0x430bd4_UnitIconWithRankBadgeDraw.md |
| Status | written |
| Build order | 3 |
| Tracker | 1047 |
| Rules | UI U4.4 |
| Arguments | stdcall ret 0xc; x:i32@[ebp+8] (point the icon is drawn at, before the frame's hot spot); y:i32@[ebp+0xc] (the routine adds the hot spot to this slot); unit:ptr@[ebp+0x10] (unit record) |
| Returns | i32@eax the icon's width in pixels |
| Reads | 0x47953c:ptr frame list of sprite group 17, rank badges; unit + 6 (i8 type), + 8 (i8 owner), + 0x28 (i16 experience); frame record + 0 (i16 hot spot x), + 2 (i16 hot spot y), + 4 (i16 width, also the row length), + 6 (i16 height), + 8 (ptr picture) |
| Writes | none |
| Random | none |
| Calls | 0x430b24 UnitIconFrameRecord; 0x43a60f ScreenPictureCopyInClipped; 0x4239d9 UnitRankFromExperience |
| Called by | 0x430cff WorldMapViewUnitIconAtStackPlaceDraw; 0x4312cd SettlementViewOtherPlayersUnitIconsDraw; 0x43130d SettlementViewOwnerUnitIconsDraw; 0x43134d SettlementViewWaitingUnitIconsDraw |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Draws a unit's world icon at (x, y) plus the frame's hot spot with pixel 0 transparent, then for rank 1 or 2 the rank badge (frame rank - 1) at the icon's right and top edges plus the badge's hot spot less its size. Returns the icon's width.

## How it is used

The three icon rows of the settlement view caption step by the returned width + 4.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x430bd4-0x430bd9
ptr unit = argument 3                                            ; 0x430bda
i32 icon_left = argument 1                                       ; 0x430bdd
ptr icon = UnitIconFrameRecord 0x430b24(sx8(i8[unit + 8]), sx8(i8[unit + 6]))     # the unit's owner and type; the world icon's frame record: + 0 hot spot x, + 2 hot spot y, + 4 width, + 6 height (all i16), + 8 ptr pixels ; 0x430be0-0x430bef
icon_left = icon_left + sx16(i16[icon + 0])     # x plus the hot spot ; 0x430bf1-0x430bf4
i32 icon_top = argument 2 + sx16(i16[icon + 2])     # y plus the hot spot; kept in the argument's slot ; 0x430bf6-0x430bfa
ScreenPictureCopyInClipped 0x43a60f(ptr[icon + 8], icon_left, icon_top, sx16(i16[icon + 4]), sx16(i16[icon + 6]), sx16(i16[icon + 4]), 0)     # width, height, row length = width, mode 0 (pixel 0 transparent) ; 0x430bfd-0x430c15
u32 rank = UnitRankFromExperience 0x4239d9(sx16(i16[unit + 0x28]))     # 0, 1 or 2 ; 0x430c1a-0x430c24
if rank == 1 or rank == 2     # rank 0, or any rank above 2 (the routine never gives one), draws no badge ; 0x430c26-0x430c30
    ptr badge = ptr[0x47953c] + (rank << 4) - 0x10     # sprite group 17 (rank badges), frame rank - 1; 16-byte frame records ; 0x430c32-0x430c3b
    i32 badge_left = sx16(i16[icon + 4]) + icon_left + sx16(i16[badge + 0]) - sx16(i16[badge + 4])     # the icon's right edge plus the badge's hot spot less its width ; 0x430c3e-0x430c4d
    i32 badge_top = sx16(i16[badge + 2]) + icon_top - sx16(i16[badge + 6])     # the icon's top plus the badge's hot spot less its height ; 0x430c4f-0x430c5a
    ScreenPictureCopyInClipped 0x43a60f(ptr[badge + 8], badge_left, badge_top, sx16(i16[badge + 4]), sx16(i16[badge + 6]), sx16(i16[badge + 4]), 0)     # mode 0: pixel 0 transparent ; 0x430c5c-0x430c72
end
return sx16(i16[icon + 4])     # the icon's width                ; 0x430c77
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x430c7b-0x430c7f
```
