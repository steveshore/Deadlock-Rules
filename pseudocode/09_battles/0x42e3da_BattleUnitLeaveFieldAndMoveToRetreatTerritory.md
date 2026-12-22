# 0x42e3da BattleUnitLeaveFieldAndMoveToRetreatTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42e3da |
| Name | BattleUnitLeaveFieldAndMoveToRetreatTerritory |
| Range | 0x42e3da-0x42e4ba 224 sha256:195bac1667c24ae4238df73acb5a62b92cf32545033e59b93312b5be02d5d928 |
| System | 9 |
| File | 09_battles/0x42e3da_BattleUnitLeaveFieldAndMoveToRetreatTerritory.md |
| Status | written |
| Build order | 23 |
| Tracker | 994 |
| Rules | F20.2; F20.4 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record of the unit that leaves the field) |
| Returns | none |
| Reads | unit + 0x0 (ptr map unit record, 0 for a fortification), + 0x4 (u32 unit type), + 0x14 (i16 retreat territory number, -1 none), + 0x18 (u8 side: player number), + 0x19 (i8 column, read back after it is set to 127), + 0x1a (i8 row, read back after it is set to 127), + 0x1b (i8 previous column), + 0x1c (i8 previous row), + 0x24 (ptr sprite); 0x4d10c4:ptr current battle record, + 0x8 (i16 attacking player); 0x498551:i8 unit table byte 17 movement type (24-byte records from 0x498540; 2 sea); 0x478f44:u32 watched battle replay flag (1 while a battle is replayed); 0x4bfdcc:u32 attackers alive; 0x4bfdd0:u32 defenders alive; 0x4d10cc:u8 battle field cells (27 x 18 bytes, + 27 x row + column; bit 0x1 occupied; the address is also used as a number); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number) |
| Writes | unit + 0x17 (u8 alive = 0), + 0x19 (u8 column = 127, then 126 when the retreat move is refused), + 0x1a (u8 row = 127); 0x4bfdcc:u32 attackers alive - 1 (unit on the attacking player's side); 0x4bfdd0:u32 defenders alive - 1 (any other side); 0x4d10cc:u8 battle field cells, bit 0x1 cleared in the previous cell, and for a ship also in the byte for column 127 row 127 (0x4d1eb0, outside the field); map unit + 0xa (u8 move points left = 127), + 0x44 (ptr destination = 0), only in a live run with a retreat territory |
| Random | none |
| Calls | 0x421841 SpriteFreeWithAttachedSprites; 0x424132 JuggernautRaceValueOfBattleUnit; 0x452995 SoundEffectJuggernautLoopStop; 0x422886 UnitMoveToTerritory |
| Called by | 0x42e5ab BattleUnitMoveStep; 0x42f9eb BattleEndCheckWithTickLimit |
| Data | units.csv |
| Tests | T3-0x42e3da-01 |

## What it does

Takes a battle unit off the field (spec F20.4 .258307): alive 0, column and row 127, one off the attackers alive or the defenders alive count, the occupied bit cleared in its previous cell (and for a ship in the byte for cell 127, 127). In a watched replay it only frees the unit's sprite (0x421841) and stops a Juggernaut's engine loop (0x452995); in the live run a unit with a retreat territory and a map unit gets move points 127 and no destination and is moved there by UnitMoveToTerritory 0x422886 (came-from 0), and a refused move sets its column to 126, which marks it to be destroyed after the battle.

## How it is used

Called by the move step 0x42e5ab when a retreating unit reaches its edge (0x42e6be) or after 101 failed moves (0x42e970), and by BattleEndCheckWithTickLimit 0x42f9eb for every attacker at tick 750. Draw order: it draws nothing itself, and 0x421841, JuggernautRaceValueOfBattleUnit 0x424132 and 0x452995 draw nothing; UnitMoveToTerritory 0x422886 has Random none (its call tree reaches a draw only when a unit is disbanded with 0x44575c and SendCommand 0x446945 applies received commands while it waits for a computer player in a network game).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x42e3da-0x42e3dd
ptr unit = argument 1     # battle unit record                     ; 0x42e3de
u8[unit + 0x17] = 0     # alive: no longer                         ; 0x42e3e1
u8[unit + 0x19] = 0x7f     # column 127: off the field             ; 0x42e3e5
u8[unit + 0x1a] = 0x7f     # row 127: off the field                ; 0x42e3e9
u32 side = zx8(u8[unit + 0x18])     # side: player number          ; 0x42e3ed-0x42e3ef
ptr battle = u32[0x4d10c4]     # current battle record              ; 0x42e3f2
u32 is_attacker = (side == sx16(i16[battle + 0x8]))     # the battle record's attacking player ; 0x42e3f8-0x42e401
if is_attacker != 0                                                ; 0x42e404-0x42e406
    u32[0x4bfdcc] = u32[0x4bfdcc] - 1     # attackers alive; then jumps past the else ; 0x42e408-0x42e40e
else
    u32[0x4bfdd0] = u32[0x4bfdd0] - 1     # defenders alive        ; 0x42e410
end
# field byte u8[0x4d10cc + 27 x row + column]: bit 0x1 occupied
i32 previous_row = sx8(i8[unit + 0x1c])                            ; 0x42e416
i32 previous_column = sx8(i8[unit + 0x1b])                         ; 0x42e41a
u8[0x4d10cc + previous_row * 27 + previous_column] = u8[0x4d10cc + previous_row * 27 + previous_column] & 0xfe     # the previous cell is no longer occupied; done for every movement type, so an aircraft, which never marks a cell, clears another unit's mark there (spec .614698) ; 0x42e41e-0x42e429
i32 move_type = sx8(i8[0x498551 + u32[unit + 0x4] * 24])     # unit table byte 17 of the unit's type (+0x4): 1 ground, 2 sea, 3 air ; 0x42e42d-0x42e433
if move_type == 2     # a ship                                     ; 0x42e43b-0x42e43e
    i32 row = sx8(i8[unit + 0x1a])     # 127, set above            ; 0x42e440
    i32 column = sx8(i8[unit + 0x19])     # 127, set above         ; 0x42e444
    u8[0x4d10cc + row * 27 + column] = u8[0x4d10cc + row * 27 + column] & 0xfe     # byte 0x4d10cc + 127 x 27 + 127 = 0x4d1eb0, outside the field ; 0x42e448-0x42e453
end
if u32[0x478f44] != 0     # watched battle replay flag: the battle is shown ; 0x42e457-0x42e45e
    SpriteFreeWithAttachedSprites 0x421841(u32[unit + 0x24])     # free the unit's sprite and its attached children ; 0x42e460-0x42e463
    if JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0     # Juggernaut applies ; 0x42e468-0x42e470
        SoundEffectJuggernautLoopStop 0x452995(unit)     # stop its Juggernaut engine loop ; 0x42e472-0x42e473
    end
    return     # jumps to the frame exit                           ; 0x42e478
end
if u16[unit + 0x14] == 0xffff     # retreat territory number: -1 none ; 0x42e47a-0x42e47f
    return     # jumps to the frame exit                           ; 0x42e47f
end
if u32[unit + 0x0] == 0     # no map unit record (fortification)   ; 0x42e481-0x42e484
    return     # jumps to the frame exit                           ; 0x42e484
end
ptr map_unit = u32[unit + 0x0]                                     ; 0x42e486
u8[map_unit + 0xa] = 0x7f     # move points left 127 (the move order never reads it) ; 0x42e488
u32[u32[unit + 0x0] + 0x44] = 0     # destination: none            ; 0x42e48c-0x42e490
ptr retreat_territory = 0x4f241e + sx16(i16[unit + 0x14]) * 0x6ce     # territory record of the retreat territory (signed product, lower 32 bits kept) ; 0x42e495-0x42e49f
if UnitMoveToTerritory 0x422886(u32[unit + 0x0], retreat_territory, 0) == 0     # pushed 0, then the territory, then the unit; the move is refused ; 0x42e493, 0x42e4a5-0x42e4af
    u8[unit + 0x19] = 0x7e     # column 126: the unit is destroyed after the battle ; 0x42e4b1
end
frame pop ebx; pop ebp; ret 4                                      ; 0x42e4b5-0x42e4b7
```
