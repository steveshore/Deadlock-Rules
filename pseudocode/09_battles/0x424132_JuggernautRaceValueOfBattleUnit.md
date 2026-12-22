# 0x424132 JuggernautRaceValueOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x424132 |
| Name | JuggernautRaceValueOfBattleUnit |
| Range | 0x424132-0x424171 63 sha256:4168379684a154af3eceb6ad5d98b4aa6c75a296a6c6edb24c0354988b587f0f |
| System | 9 |
| File | 09_battles/0x424132_JuggernautRaceValueOfBattleUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 807 |
| Rules | Formulas 8; 11; F11.1 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record) |
| Returns | i32@eax the owner's race table row 28 value (Juggernaut switch: Tarth not 0, the others 0 in the standard table) when the unit is infantry on the Juggernaut order, else 0; not 0 means Juggernaut applies |
| Reads | unit + 0x4 (u32 unit type), + 0x9 (u8 battle order), + 0x18 (u8 side: player number); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8788:i16 race table row 28 (working table 0x4b8600 + 14 x 28, value per race) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x423c0c; 0x423c2d AttackOfBattleUnit; 0x423d6c DefenseOfBattleUnit; 0x423eab MoveDelayOfBattleUnit; 0x423f6e RangeSquaredOfBattleUnit; 0x423fdc BaseHitChanceOfBattleUnit; 0x42d5e0 BattleBuildingPickedByJuggernaut; 0x42da92 BattleUnitTargetChooseOnMoveOrFire; 0x42e3da BattleUnitLeaveFieldAndMoveToRetreatTerritory; 0x42e5ab BattleUnitMoveStep; 0x42eaec BattleUnitFireStep; 0x43bc64 SpriteSetCombatPhaseLoad; 0x452b50 SoundEffectBattleUnitDeath; 0x452d33 BattleViewUnitSpritesCreate |
| Data | units.csv; races.csv |
| Tests | T3-0x424132-01 |

## What it does

Gives the Juggernaut value of a battle unit (spec F11.1 .252615): 0 unless the unit's battle order is Juggernaut (2) and its class is infantry (1); then the race table row 28 entry of the unit's owner's race, used only as a switch.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x424132-0x424133
ptr unit = argument 1     # battle unit record                   ; 0x424135
if u8[unit + 0x9] != 2, return 0     # battle order is not Juggernaut ; 0x424138-0x42413c, 0x42416b
if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) != 1, return 0     # unit table byte 11 class: not infantry (dec, then jne) ; 0x42413e-0x42414d
i32 owner = zx8(u8[unit + 0x18])     # side: player number       ; 0x42414f
i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player record + 2 race ; 0x424153-0x424159
i32 value = sx16(i16[0x4b8788 + race * 2])     # race table row 28 Juggernaut switch (Tarth; 0 = none) ; 0x424161
return value     # goes to the frame exit                        ; 0x424169
frame pop ebp; ret 4     # eax holds the value (0 from 0x42416b on every early return) ; 0x42416d-0x42416e
```
