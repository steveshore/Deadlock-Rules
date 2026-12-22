# 0x4240f3 BerserkRaceValueOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4240f3 |
| Name | BerserkRaceValueOfBattleUnit |
| Range | 0x4240f3-0x424132 63 sha256:1cefa64a8fd0cc0845ebfa90b9ca0cd161ad9cde452aacc70fed5125024f457b |
| System | 9 |
| File | 09_battles/0x4240f3_BerserkRaceValueOfBattleUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 806 |
| Rules | Formulas 8; 11 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record) |
| Returns | i32@eax the owner's race table row 27 value (Berserk switch: Human not 0, the others 0 in the standard table) when the unit is infantry on the Berserk order, else 0; not 0 means Berserk applies |
| Reads | unit + 0x4 (u32 unit type), + 0x9 (u8 battle order), + 0x18 (u8 side: player number); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b877a:i16 race table row 27 (working table 0x4b8600 + 14 x 27, value per race) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x423beb; 0x423c2d AttackOfBattleUnit; 0x423d6c DefenseOfBattleUnit; 0x42bb67 BattleUnitRetreatTerritoryChoose; 0x43bc64 SpriteSetCombatPhaseLoad; 0x452815 SoundEffectBattleCries; 0x452d33 BattleViewUnitSpritesCreate |
| Data | units.csv; races.csv |
| Tests | T3-0x4240f3-01 |

## What it does

Gives the Berserk value of a battle unit (spec F11.1 .252615): 0 unless the unit's battle order is Berserk (1) and its class is infantry (1); then the race table row 27 entry of the unit's owner's race, used only as a switch.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4240f3-0x4240f4
ptr unit = argument 1     # battle unit record                   ; 0x4240f6
if u8[unit + 0x9] != 1, return 0     # battle order is not Berserk ; 0x4240f9-0x4240fd, 0x42412c
if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) != 1, return 0     # unit table byte 11 class: not infantry (dec, then jne) ; 0x4240ff-0x42410e
i32 owner = zx8(u8[unit + 0x18])     # side: player number       ; 0x424110
i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player record + 2 race ; 0x424114-0x42411a
i32 value = sx16(i16[0x4b877a + race * 2])     # race table row 27 Berserk switch (Human; 0 = none) ; 0x424122
return value     # goes to the frame exit                        ; 0x42412a
frame pop ebp; ret 4     # eax holds the value (0 from 0x42412c on every early return) ; 0x42412e-0x42412f
```
