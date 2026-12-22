# 0x42402a MindBlastRaceValueOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42402a |
| Name | MindBlastRaceValueOfBattleUnit |
| Range | 0x42402a-0x42408a 96 sha256:87f2afa18e1abbd12cbdea07eef3d72d601479976f20507fb7c1140c91656b19 |
| System | 9 |
| File | 09_battles/0x42402a_MindBlastRaceValueOfBattleUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 804 |
| Rules | Formulas 11; F11.1; F11.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record) |
| Returns | i32@eax the owner's race table row 25 value (Mind Blast: Cyth 3, the others 0 in the standard table) when Mind Blast can apply, else 0; not 0 means Mind Blast applies, and the value is also the damage of a Mind Blast hit |
| Reads | unit + 0x4 (u32 unit type), + 0x18 (u8 side: player number), + 0x28 (ptr unit target); target + 0x4 (u32 unit type); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b875e:i16 race table row 25 (working table 0x4b8600 + 14 x 25, value per race) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x423f19 FireDelayOfBattleUnit; 0x423f6e RangeSquaredOfBattleUnit; 0x42e982 BattleShotHitRoll; 0x42eaec BattleUnitFireStep |
| Data | units.csv; races.csv |
| Tests | T3-0x42402a-01 |

## What it does

Gives the Mind Blast value of a battle unit (spec F11.1 .254421): 0 unless the unit is a Command Corps (type 15) with a unit target whose class is neither warhead (9) nor fortification (10); then the race table row 25 entry of the unit's owner's race.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42402a-0x42402b
ptr unit = argument 1     # battle unit record                   ; 0x42402d
if u32[unit + 0x4] != 15, return 0     # not a Command Corps     ; 0x424030-0x424034, 0x424084
if u32[unit + 0x28] == 0, return 0     # no unit target          ; 0x424036-0x42403a
ptr target = u32[unit + 0x28]     # current unit target          ; 0x42403c
if sx8(i8[0x49854b + u32[target + 0x4] * 24]) == 9, return 0     # unit table byte 11 class of the target's type: warhead ; 0x42403f-0x424050
target = u32[unit + 0x28]                                        ; 0x424052
if sx8(i8[0x49854b + u32[target + 0x4] * 24]) == 10, return 0     # class read again: fortification ; 0x424055-0x424066
i32 owner = zx8(u8[unit + 0x18])     # side: player number       ; 0x424068
i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player record + 2 race ; 0x42406c-0x424072
i32 value = sx16(i16[0x4b875e + race * 2])     # race table row 25 Mind Blast (Cyth 3; 0 = none) ; 0x42407a
return value     # goes to the frame exit                        ; 0x424082
frame pop ebp; ret 4     # eax holds the value (0 from 0x424084 on every early return) ; 0x424086-0x424087
```
