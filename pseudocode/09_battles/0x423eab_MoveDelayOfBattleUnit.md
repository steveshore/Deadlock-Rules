# 0x423eab MoveDelayOfBattleUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423eab |
| Name | MoveDelayOfBattleUnit |
| Range | 0x423eab-0x423f19 110 sha256:e48aa6ed39abc820447380b7047a8ac78833014e35e14be83e4ed0ac8b0579ad |
| System | 9 |
| File | 09_battles/0x423eab_MoveDelayOfBattleUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 800 |
| Rules | F11.1 + Formulas 8 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record, or the temporary record of 0x423aa7) |
| Returns | i32@eax the unit's battle move delay in battle ticks, at least 0 |
| Reads | unit + 0x4 (u32 unit type), + 0x18 (u8 side: player number); 0x498555:i8 unit table byte 21 move delay (24-byte records from 0x498540); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8830:i16 race table row 40 battle move delay (working race table 0x4b8600 + 14 x 40, 16-bit value per race) |
| Writes | none |
| Random | none |
| Calls | 0x424132 JuggernautRaceValueOfBattleUnit |
| Called by | 0x423b67 MoveDelayOfMapUnit; 0x42bcbc BattleUnitAddFromMapUnit; 0x42e5ab BattleUnitMoveStep; 0x42f7fc BattleReplayFieldAndUnitsReset |
| Data | units.csv; races.csv |
| Tests | T3-0x423eab-01 |

## What it does

Gives a battle unit's move delay (spec F11.1 .253526): unit table byte 21 plus the owner's race table row 40, divided by 2 (signed, rounds toward zero) when Juggernaut (0x424132) applies, and at least 0.

## How it is used

Sets the move countdown after each move on the battle field (F20.2 adds the terrain change); the map-unit version 0x423b67 passes it a temporary record.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx             ; 0x423eab-0x423eb1
ptr unit = argument 1     # battle unit record                   ; 0x423eb2
i32 base_delay = sx8(i8[0x498555 + u32[unit + 0x4] * 24])     # unit table byte 21 move delay (24-byte records from 0x498540) ; 0x423eb5-0x423ebb
i32 owner = zx8(u8[unit + 0x18])     # side: player number       ; 0x423ec3-0x423ec5
i32 race = sx8(i8[0x4ed50e + owner * 0x25e])     # player records + 2 race (imul by 0x12f, then x 2) ; 0x423ec8-0x423ece
i32 move_delay = base_delay + sx16(i16[0x4b8830 + race * 2])     # race table row 40 battle move delay ; 0x423ed6-0x423ee0
if JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0           ; 0x423ee3-0x423eeb
    move_delay = move_delay / 2     # idiv: signed, rounds toward zero; the quotient is kept ; 0x423eed-0x423ef8
end
i32 least = 0                                                    ; 0x423efb-0x423efd
if least > move_delay (signed), move_delay = least     # at least 0 (picks the address of the larger, then reads it) ; 0x423f00-0x423f0d
return move_delay                                                ; 0x423f10
frame pop ebx; pop ecx; pop ecx; pop ebp; ret 4                  ; 0x423f12-0x423f16
```
