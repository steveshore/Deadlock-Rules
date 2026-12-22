# 0x455c5c SpyMissionAllowedForPlayerAndUnitType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455c5c |
| Name | SpyMissionAllowedForPlayerAndUnitType |
| Range | 0x455c5c-0x455cc5 105 sha256:8f5b8e817366e2aa75aa4066b5575c77e850deacedf7a8bf783eef94067a4ad2 |
| System | 10 |
| File | 10_missions_events/0x455c5c_SpyMissionAllowedForPlayerAndUnitType.md |
| Status | written |
| Build order | 0 |
| Tracker | 1906 |
| Rules | Formulas 24 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); unit_type:i32@[ebp+0xc] (unit type 0 to 24) |
| Returns | i32@eax 1 when a unit of that type of that player may take the Spy mission (be cloaked), else 0 |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x4b88a0:u16 race table row 48 infantry Spy ability (working table 0x4b8600 + 14 x 48, 16-bit value per race); 0x4990e4:i16 Advanced Cloaking known-by bits (technology 32) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4140a9 ComputerPlayerEnemyAndTaskForceKindChoose; 0x41b78c WarMinisterUnitNeedsByContinent; 0x455cc5 SpyMissionAllowedForUnit |
| Data | races.csv; units.csv; technologies.csv |
| Tests | T3-0x455c5c-01 |

## What it does

Says whether the player may put a unit of this type on the Spy mission (spec Missions .172562, Formulas 24): Scouts (23) and Supernova Spyjets (11) always, infantry (class 1) when the player's race has the infantry Spy ability (race table row 48, Uva Mosk), and with Advanced Cloaking known also Sea Transports (12) and every infantry unit.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x455c5c-0x455c60
i32 unit_type = argument 2                                       ; 0x455c61
i32 player = argument 1                                          ; 0x455c64
i32 record_words = player * 0x12f     # signed, lower 32 bits kept; the player record is 0x25e bytes ; 0x455c67
i32 race = sx8(i8[0x4ed50e + record_words * 2])     # player records + 2 race ; 0x455c6d
i32 class = sx8(i8[0x49854b + unit_type * 24])     # unit table byte 11 class ; 0x455c75-0x455c78
if unit_type == 23, return 1     # Scout                         ; 0x455c80-0x455c83
if unit_type == 11, return 1     # Supernova Spyjet              ; 0x455c85-0x455c88
if u16[0x4b88a0 + race * 2] != 0     # race table row 48 infantry Spy ability ; 0x455c8a-0x455c93
    if class == 1, return 1     # infantry                       ; 0x455c95-0x455c98
end
u32 known = (1 << (player & 31)) & sx16(i16[0x4990e4])     # Advanced Cloaking known-by bits (technology 32) ; 0x455c9a-0x455ca3
if known == 0, return 0                                          ; 0x455caa-0x455cac
if unit_type == 12, return 1     # Sea Transport                 ; 0x455cae-0x455cb1
class = class - 1; if class != 0, return 0     # not infantry    ; 0x455cb3-0x455cb4
# the two exits the returns above jump to
return 1                                                         ; 0x455cb6-0x455cbb
return 0                                                         ; 0x455cbd
frame pop esi; pop ebx; pop ebp; ret 8     # returns eax         ; 0x455cbf-0x455cc2
```
