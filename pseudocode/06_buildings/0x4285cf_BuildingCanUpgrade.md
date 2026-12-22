# 0x4285cf BuildingCanUpgrade
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4285cf |
| Name | BuildingCanUpgrade |
| Range | 0x4285cf-0x42864f 128 sha256:1b349d696368682127e7a792da077fe24a5dd5fc06b11355ac757d4a3b32d56e |
| System | 6 |
| File | 06_buildings/0x4285cf_BuildingCanUpgrade.md |
| Status | written |
| Build order | 0 |
| Tracker | 906 |
| Rules | Formulas 31 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (building record) |
| Returns | i32@eax 1 when the building can upgrade to the next building type, else 0 |
| Reads | building+0x4:i8 type; building+0x5:i8 family; building+0x8:i16 territory number; 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x6ce x number, + 0x20); 0x4979ab:u8 building table byte 7 family (0x4979a4 + 40 x type); 0x4979c9:i8 building table byte 37 technology needed (0x4979a4 + 40 x type); 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42864f UpgradeLaborOfBuilding; 0x429ad6 BuildingBarKindsSet |
| Data | buildings.csv; technologies.csv |
| Tests | T3-0x4285cf-01 |

## What it does

Says whether a building can upgrade (Formulas 31): its territory has an owner, its type is below 34, its family (+ 0x5) is not 14 (defenses), the next type in the building table has the same family (byte 7), and the next type needs no technology (byte 37 = 0) or the territory's owner knows it (technology table known-by bits).

## How it is used

The owner tested is the territory's owner, not a player argument; a building in an unowned territory never upgrades.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4285cf-0x4285d3
ptr building = argument 1                                        ; 0x4285d4
i32 type = sx8(i8[building + 0x4])                               ; 0x4285d7
i32 next_type = type + 1                                         ; 0x4285db
i32 territory_number = sx16(i16[building + 0x8])                 ; 0x4285de
i32 owner = sx8(i8[0x4f243e + territory_number * 0x6ce])     # territory record + 0x20 owner; index x 0x367 x 2 ; 0x4285e2-0x4285e8
if owner == -1, go to cannot     # territory owned by no colony  ; 0x4285f0-0x4285f3
if type >= 34 (signed), go to cannot     # the Native Shrine and above ; 0x4285f5-0x4285f8
if sx8(i8[building + 0x5]) == 14, go to cannot     # family 14: defenses ; 0x4285fa-0x428601
// family (building table byte 7) of this type and of the next type: only the low byte of the register is replaced and compared
if u8[0x4979ab + type * 40] != u8[0x4979ab + next_type * 40], go to cannot ; 0x428603-0x428617
i32 technology = sx8(i8[0x4979c9 + next_type * 40])     # building table byte 37 of the next type: technology needed ; 0x428619-0x42861c
if technology != 0     # 0 needs no technology               ; 0x428624-0x428626
    u32 player_bit = 1 << (owner & 31)                           ; 0x428628-0x42862f
    if player_bit & sx16(i16[0x498be4 + technology * 40]) == 0, go to cannot     # technology table + 0 known-by bits ; 0x428631-0x42863e
end
return 1                                                         ; 0x428640-0x428645
cannot: return 0                                                 ; 0x428647
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x428649-0x42864c
```
