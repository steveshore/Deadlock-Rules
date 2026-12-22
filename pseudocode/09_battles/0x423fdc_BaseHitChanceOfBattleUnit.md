# 0x423fdc BaseHitChanceOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423fdc |
| Name | BaseHitChanceOfBattleUnit |
| Range | 0x423fdc-0x42402a 78 sha256:a4ffbe7d7a3695df012d61e9888979c1bff50b5b809bf47cc7f71370d942b349 |
| System | 9 |
| File | 09_battles/0x423fdc_BaseHitChanceOfBattleUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 803 |
| Rules | Formulas 11; F11.1 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record) |
| Returns | i32@eax the base hit chance in percent (100 under Juggernaut, else 50 + 15 x rank + race table row 39) |
| Reads | unit + 0xa (i16 experience), + 0x18 (u8 side: player number); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8822:i16 race table row 39 hit chance change (working table 0x4b8600 + 14 x 39, 16-bit value per race) |
| Writes | none |
| Random | none |
| Calls | 0x424132 JuggernautRaceValueOfBattleUnit; 0x4239d9 UnitRankFromExperience |
| Called by | 0x423bca BaseHitChanceOfMapUnit; 0x42e982 BattleShotHitRoll |
| Data | races.csv |
| Tests | T3-0x423fdc-01 |

## What it does

Gives the base hit chance of a battle unit (spec F11.1 .254287): 100 under Juggernaut (0x424132); otherwise 15 x the rank of its experience (0x4239d9: below 100 gives 0, 100 to 400 gives 1, above 400 gives 2) + the owner's race entry of race table row 39 (0 for every race in the standard table) + 50.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                        ; 0x423fdc-0x423fdf
ptr unit = argument 1     # battle unit record                ; 0x423fe0
if JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0        ; 0x423fe3-0x423feb
    return 100     # Juggernaut; jumps to the frame exit      ; 0x423fed-0x423ff2
end
i32 rank = call 0x4239d9(sx16(i16[unit + 0xa]))     # rank of the experience: below 100 gives 0, 100 to 400 gives 1, above 400 gives 2 ; 0x423ff4-0x423ff9
i32 chance = (rank << 4) - rank     # 15 x rank           ; 0x423ffe-0x424003
i32 owner = zx8(u8[unit + 0x18])     # side: player number    ; 0x424005-0x424007
i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player record + 2 race (owner x 0x12f, then x 2) ; 0x42400a-0x424010
chance = chance + sx16(i16[0x4b8822 + race * 2])     # race table row 39 hit chance change ; 0x424018-0x424020
return chance + 50                                            ; 0x424022
frame pop ebx; pop ebp; ret 4                                 ; 0x424025-0x424027
```
