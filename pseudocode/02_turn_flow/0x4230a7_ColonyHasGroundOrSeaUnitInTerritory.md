# 0x4230a7 ColonyHasGroundOrSeaUnitInTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4230a7 |
| Name | ColonyHasGroundOrSeaUnitInTerritory |
| Range | 0x4230a7-0x423152 171 sha256:cd56eaca81793f52c24560bf20400439119a34357ba1f297b673fe1a19047e86 |
| System | 2 |
| File | 02_turn_flow/0x4230a7_ColonyHasGroundOrSeaUnitInTerritory.md |
| Status | written |
| Build order | 1 |
| Tracker | 781 |
| Rules | F23.4 (.200254) |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); colony:i32@[ebp+0xc] (player number) |
| Returns | u32@eax 1 when the colony has a ground or sea unit not on a covert mission among the territory's invaders or defenders, else 0 |
| Reads | 0x498551:i8 unit table move type (table 0x498540 + 0x11, 24-byte records); territory + 0x7a (ptr first invader), + 0x76 (ptr first defender); unit + 0x54 (ptr next unit), + 8 (i8 owner), + 6 (i8 type) |
| Writes | none |
| Random | none |
| Calls | 0x422ff1 UnitIsOnCovertMission |
| Called by | 0x4232da TerritoryCleanUpAfterBattle |
| Data | units.csv |
| Tests |  |

## What it does

Tells whether a colony has a ground or sea unit in a territory (spec F23.4 .200254). It walks the territory's invaders list (territory + 0x7a), then its defenders list (territory + 0x76), both linked through unit + 0x54, and returns 1 at the first unit that is owned by the colony (signed byte unit + 8 equal to the colony argument), is not on a covert mission (0x422ff1 gives 0) and whose unit type (signed byte unit + 6) has class 1 or 2 in the unit table (signed byte at 0x498540 + 24 x type + 0x11). Otherwise it returns 0.

## How it is used

Its only caller is TerritoryCleanUpAfterBattle 0x4232da (calls at 0x4233ac, 0x423443, 0x423482): a non-covert invader moves to the defenders, and may take the territory, only when its colony has such a unit there or already owns the territory.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                ; 0x4230a7-0x4230ac
i32 colony = argument 2                                         ; 0x4230ad
ptr unit_table = 0x498540     # 24-byte records                 ; 0x4230b0
ptr territory = argument 1                                      ; 0x4230b5
ptr unit = u32[territory + 0x7a]     # first invader            ; 0x4230b8
if unit == 0, go to defenders                                   ; 0x4230bb-0x4230bd
invader_loop: if colony != sx8(i8[unit + 8]) owner, go to invader_next ; 0x4230bf-0x4230c5
if call 0x422ff1(unit) != 0, go to invader_next     # on a covert mission ; 0x4230c7-0x4230cf
if sx8(i8[unit_table + sx8(i8[unit + 6]) type * 24 + 0x11]) class == 2, go to found ; 0x4230d1-0x4230e0
if sx8(i8[unit_table + sx8(i8[unit + 6]) type * 24 + 0x11]) class - 1 != 0, go to invader_next ; 0x4230e2-0x4230ef
found: u32 result = 1; go to done                               ; 0x4230f1-0x4230f6
invader_next: unit = u32[unit + 0x54]                           ; 0x4230f8
if unit != 0, go to invader_loop                                ; 0x4230fb-0x4230fd
defenders: unit = u32[territory + 0x76]     # first defender    ; 0x4230ff-0x423102
if unit == 0, go to none                                        ; 0x423105-0x423107
defender_loop: if colony != sx8(i8[unit + 8]) owner, go to defender_next ; 0x423109-0x42310f
if call 0x422ff1(unit) != 0, go to defender_next                ; 0x423111-0x423119
if sx8(i8[unit_table + sx8(i8[unit + 6]) type * 24 + 0x11]) class == 2, go to found_defender ; 0x42311b-0x42312a
if sx8(i8[unit_table + sx8(i8[unit + 6]) type * 24 + 0x11]) class - 1 != 0, go to defender_next ; 0x42312c-0x423139
found_defender: result = 1; go to done                          ; 0x42313b-0x423140
defender_next: unit = u32[unit + 0x54]                          ; 0x423142
if unit != 0, go to defender_loop                               ; 0x423145-0x423147
none: result = 0                                                ; 0x423149
done: return result     # in eax ; 0x42314b
frame pop edi, esi, ebx; pop ebp; ret 8 ; 0x42314b-0x42314f
```
