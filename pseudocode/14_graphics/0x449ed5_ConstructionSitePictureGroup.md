# 0x449ed5 ConstructionSitePictureGroup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x449ed5 |
| Name | ConstructionSitePictureGroup |
| Range | 0x449ed5-0x449f6e 153 sha256:1f4b457d9896b9942c108d90d48355bbef1909e390c3213f48e59cf203a8bb53 |
| System | 14 |
| File | 14_graphics/0x449ed5_ConstructionSitePictureGroup.md |
| Status | written |
| Build order | 2 |
| Tracker | 1635 |
| Rules | UI U10.4 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record of a construction site, labor left not 0); 0x577f7c must hold the territory whose owner and terrain set the price |
| Returns | i32@eax the sprite group of the construction site picture: 99 (100 for a 2 x 2 building) while the materials are not all in; else 93 under 30 % of the labor done, 94 under 60 %, else 95; 96, 97, 98 for a 2 x 2 building |
| Reads | 0x577f7c:ptr territory of the settlement view (+ 0x20 i8 owner, + 0x21 i8 terrain); 0x4ed50c:address player records of 0x25e bytes (the address is used as a number); building + 0x2 (u8 flags, bit 0x2 materials in), + 0x4 (i8 building type), + 0x14 (i16 labor left, read signed); 0x4979ad:i8 building table byte 9 size (40-byte records from 0x4979a4); local price record filled by PriceOfBuildingType 0x4295cd (+ 0 i32 full labor) |
| Writes | local price record (0x34 bytes on the stack) by PriceOfBuildingType 0x4295cd |
| Random | none |
| Calls | 0x4295cd PriceOfBuildingType |
| Called by | 0x42c024 BattleBuildingOrFortificationAddFromBuilding; 0x449f6e SettlementViewBuildingFrame; 0x44ac60 SettlementViewSpritesCreate |
| Data | buildings.csv; sprite_groups.json |
| Tests | T3-0x449ed5-01 |

## What it does

Gives the picture group of a construction site (UI U10.4): with materials not all in (building + 0x2 bit 0x2 clear) group 99, or 100 for a 2 x 2 building; else the labor done in percent, (full labor - labor left) x 100 / full labor (full labor from PriceOfBuildingType 0x4295cd for the owner of territory 0x577f7c on its terrain; product signed, lower 32 bits kept; signed division rounding toward zero), picks 93 under 30, 94 under 60, else 95, plus 3 for a 2 x 2 building. The percentage is worked out first in every case.

## How it is used

The settlement drawing (0x449f6e, 0x44ac60) calls it with 0x577f7c already the viewed territory; the battle building add 0x42c024 sets 0x577f7c to the battle territory for the call and stores twice the result in the battle building entry.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx         ; 0x449ed5-0x449edb
ptr building = argument 1     # building record with labor left ; 0x449edc
# the price is the labor price for the owner of the territory of the settlement view (0x577f7c), on that territory's terrain
PriceOfBuildingType 0x4295cd(0x4ed50c + sx8(i8[u32[0x577f7c] + 0x20]) * 0x25e, sx8(i8[building + 0x4]), sx8(i8[u32[0x577f7c] + 0x21]), address of local_0x34)     # 0x577f7c territory of the settlement view: + 0x20 owner, + 0x21 terrain; owner's record among the 0x25e-byte player records from 0x4ed50c (product signed, lower 32 bits kept); fills the price record at local_0x34, + 0 full labor ; 0x449edf-0x449f08
i32 full_labor = i32 local_0x34                                ; 0x449f11
i32 percent_done = ((full_labor - sx16(i16[building + 0x14])) * 100) / full_labor     # labor left read signed; product signed, lower 32 bits kept; signed division, rounds toward zero, quotient kept; no test for a full labor of 0 ; 0x449f0d, 0x449f14-0x449f1a
i32 size = sx8(i8[0x4979ad + sx8(i8[building + 0x4]) * 40])     # building table byte 9 size: 1 or 2 squares across ; 0x449f1d-0x449f24
if (u8[building + 0x2] & 2) == 0     # flag bit 0x2 clear: the materials are not all in ; 0x449f2c-0x449f30
    i32 group = 1                                                ; 0x449f32
    if size != 2                                               ; 0x449f37-0x449f3a
        group = group - 1                                      ; 0x449f3c
    end
    group = group + 0x63     # group 99, or 100 for a 2 x 2 building ; 0x449f3d-0x449f40
else
    if percent_done < 30 (signed)                              ; 0x449f42-0x449f45
        i32 group = 0x5d     # 93                                ; 0x449f47-0x449f4c
    else
        if percent_done < 60 (signed)                          ; 0x449f4e-0x449f51
            group = 0x5e     # 94                              ; 0x449f53-0x449f58
        else
            group = 0x5f     # 95                              ; 0x449f5a
        end
    end
    if size == 2                                               ; 0x449f5f-0x449f62
        group = group + 3     # 96, 97, 98 for a 2 x 2 building ; 0x449f64
    end
end
return group                                                     ; 0x449f6b
frame pop ebx; mov esp, ebp; pop ebp; ret 4     # returns group in eax ; 0x449f67-0x449f6b
```
