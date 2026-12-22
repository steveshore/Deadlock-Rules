# 0x42408a MindControlRaceValueOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42408a |
| Name | MindControlRaceValueOfBattleUnit |
| Range | 0x42408a-0x4240f3 105 sha256:e92a73fd9057089c2a71dc48630b43d112c5d8b7209fb0f73b420eb89f48236e |
| System | 9 |
| File | 09_battles/0x42408a_MindControlRaceValueOfBattleUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 805 |
| Rules | Formulas 11; F11.1; F11.2 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record) |
| Returns | i32@eax the owner's race table row 26 value (Mind Control: Re'Lu 9, the others 0 in the standard table) when Mind Control can apply, else 0; not 0 means Mind Control applies, and the value is the range used under it |
| Reads | unit + 0x4 (u32 unit type), + 0x18 (u8 side: player number), + 0x28 (ptr unit target); target + 0x4 (u32 unit type); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b876c:i16 race table row 26 (working table 0x4b8600 + 14 x 26, value per race) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x423f19 FireDelayOfBattleUnit; 0x423f6e RangeSquaredOfBattleUnit; 0x42eaec BattleUnitFireStep |
| Data | units.csv; races.csv |
| Tests | T3-0x42408a-01 |

## What it does

Gives the Mind Control value of a battle unit (spec F11.1 .254421): 0 unless the unit is a Command Corps (type 15) with a unit target whose class is neither warhead (9) nor fortification (10) and whose type is not Militia (22); then the race table row 26 entry of the unit's owner's race.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42408a-0x42408b
ptr unit = argument 1     # battle unit record                   ; 0x42408d
if u32[unit + 0x4] != 15, return 0     # not a Command Corps     ; 0x424090-0x424094, 0x4240ed
if u32[unit + 0x28] == 0, return 0     # no unit target          ; 0x424096-0x42409a
ptr target = u32[unit + 0x28]     # current unit target          ; 0x42409c
if sx8(i8[0x49854b + u32[target + 0x4] * 24]) == 9, return 0     # unit table byte 11 class of the target's type: warhead ; 0x42409f-0x4240b0
target = u32[unit + 0x28]                                        ; 0x4240b2
if sx8(i8[0x49854b + u32[target + 0x4] * 24]) == 10, return 0     # class read again: fortification ; 0x4240b5-0x4240c6
target = u32[unit + 0x28]                                        ; 0x4240c8
if u32[target + 0x4] == 22, return 0     # target is Militia     ; 0x4240cb-0x4240cf
i32 owner = zx8(u8[unit + 0x18])     # side: player number       ; 0x4240d1
i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player record + 2 race ; 0x4240d5-0x4240db
i32 value = sx16(i16[0x4b876c + race * 2])     # race table row 26 Mind Control (Re'Lu 9; 0 = none) ; 0x4240e3
return value     # goes to the frame exit                        ; 0x4240eb
frame pop ebp; ret 4     # eax holds the value (0 from 0x4240ed on every early return) ; 0x4240ef-0x4240f0
```
