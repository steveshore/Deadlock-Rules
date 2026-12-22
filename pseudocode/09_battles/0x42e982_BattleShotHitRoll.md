# 0x42e982 BattleShotHitRoll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42e982 |
| Name | BattleShotHitRoll |
| Range | 0x42e982-0x42eaec 362 sha256:9ab4ce6161c7564057e85d5da8dc812840acf2dc77fde2b32044eb04e07d41a8 |
| System | 9 |
| File | 09_battles/0x42e982_BattleShotHitRoll.md |
| Status | written |
| Build order | 2 |
| Tracker | 998 |
| Rules | F11.2 |
| Arguments | stdcall ret 0xc; shooter:ptr@[ebp+8] (battle unit record); column:i32@[ebp+0xc] (column of the target's cell, 0 to 26); row:i32@[ebp+0x10] (row of the target's cell, 0 to 17) |
| Returns | i32@eax 1 when the shot hits, 0 when it misses |
| Reads | shooter + 0x4 (u32 unit type), + 0x18 (u8 side: player number), + 0x28 (ptr unit target, 0 when it shoots a building); unit target + 0x4 (u32 unit type); 0x4d1868:u32 distance squared (dx² + dy²) from the acting unit to its target, set by the target choice; 0x4d10c4:ptr current battle record, + 0x8 (i16 attacking player), + 0xc (u8 the defenders have a Command Corps), + 0xd (u8 the attackers have a Command Corps); 0x4d10cc:u8 battle field cells (27 x 18 bytes, + 27 x row + column; bit 0x4 road, high 4 bits the cell type; the address is also used as a number); 0x498551:i8 unit table byte 17 move type (24-byte records from 0x498540; 3 air); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 3 aircraft); 0x4d1864:u32 battle random seed |
| Writes | 0x4d1864:u32 battle random seed = seed x 0x41c64e6d + 0x3039 (lower 32 bits), only when the chance is 1 to 99 |
| Random | none |
| Calls | 0x423fdc BaseHitChanceOfBattleUnit; 0x423f6e RangeSquaredOfBattleUnit; 0x42402a MindBlastRaceValueOfBattleUnit |
| Called by | 0x42eaec BattleUnitFireStep |
| Data | battle_tables.json#tables.constants; units.csv |
| Tests | T3-0x42e982-01 |

## What it does

Rolls whether a shot hits (spec F11.2): the base hit chance (0x423fdc), +25 when the target is in the shooter's cell, else +10 when the distance squared is at most 5 and the range squared (0x423f6e) above 5, else a miss when the distance squared is beyond the range; +20 when the shooter's side has a Command Corps; -20 under Mind Blast (0x42402a); +25 on a road cell, else -25 on any cell type but 0; -20 against an aircraft unit target unless the shooter is a SAM Trooper or an aircraft, and -15 more for a Laser Squad, Militia, Scout or Colonizer. At 0 or below it misses and at 100 or more it hits, both without a draw; otherwise the battle seed steps once and the shot hits when (new seed >> 16, unsigned) mod 100 is below the chance.

## How it is used

Called by the fire step 0x42eaec at its unit target's cell, or at the cell of its building target nearest the shooter (0x42cefa). Draw order: one step of the battle seed (inline, F20) per call, only when the chance is 1 to 99; the callees draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x42e982-0x42e987
i32 column = argument 2     # the target's cell column             ; 0x42e988
ptr shooter = argument 1     # battle unit record                  ; 0x42e98b
i32 chance = BaseHitChanceOfBattleUnit 0x423fdc(shooter)     # percent ; 0x42e98e-0x42e994
i32 range_squared = RangeSquaredOfBattleUnit 0x423f6e(shooter)     ; 0x42e996-0x42e997
# u32[0x4d1868] distance_squared: dx² + dy² from the shooter to its target, set by the target choice
if u32[0x4d1868] == 0     # the target is in the shooter's cell    ; 0x42e99c-0x42e9a3
    chance = chance + 25                                           ; 0x42e9a5-0x42e9a8
else if u32[0x4d1868] <= 5 (unsigned) and range_squared > 5 (signed)     # near target, range above 5 ; 0x42e9aa-0x42e9b6
    chance = chance + 10                                           ; 0x42e9b8-0x42e9bb
else if u32[0x4d1868] > range_squared (unsigned)     # beyond the range ; 0x42e9bd-0x42e9c5
    return 0     # a miss; jumps to the frame exit                 ; 0x42e9c7-0x42e9c9
end
u32 side = zx8(u8[shooter + 0x18])     # side: player number      ; 0x42e9ce-0x42e9d0
ptr battle = u32[0x4d10c4]     # current battle record              ; 0x42e9d3
u32 is_attacker = (side == sx16(i16[battle + 0x8]))     # the battle record's attacking player ; 0x42e9d9-0x42e9e5
if is_attacker != 0                                                ; 0x42e9e7
    if u8[u32[0x4d10c4] + 0xd] != 0, chance = chance + 20     # the attackers have a Command Corps ; 0x42e9e9-0x42e9f7
else
    if u8[u32[0x4d10c4] + 0xc] != 0, chance = chance + 20     # the defenders have a Command Corps ; 0x42e9f9-0x42ea04
end
if MindBlastRaceValueOfBattleUnit 0x42402a(shooter) != 0, chance = chance - 20     # Mind Blast applies ; 0x42ea07-0x42ea11
i32 row = argument 3     # the target's cell row                  ; 0x42ea14
# field byte u8[0x4d10cc + 27 x row + column]: bit 0x1 occupied, bit 0x2 building, bit 0x4 road, high 4 bits the cell type
if (u8[0x4d10cc + row * 27 + column] & 4) != 0     # road cell   ; 0x42ea17-0x42ea2e
    chance = chance + 25                                           ; 0x42ea30-0x42ea33
else
    u32 cell_type = zx8(u8[0x4d10cc + row * 27 + column]) >> 4     # 0 to 15 (sar of a zero-extended byte; argument 3 read again) ; 0x42ea35-0x42ea47
    if trunc8(cell_type) != 0, chance = chance - 25     # cover: any terrain but clear ; 0x42ea4a-0x42ea4e
end
if u32[shooter + 0x28] != 0     # has a unit target (0 when it shoots a building) ; 0x42ea51-0x42ea55
    ptr target = u32[shooter + 0x28]                               ; 0x42ea57
    i32 target_move_type = sx8(i8[0x498551 + u32[target + 0x4] * 24])     # unit table byte 17 of the target's type (+0x4): 1 ground, 2 sea, 3 air ; 0x42ea5a-0x42ea60
    if target_move_type == 3 and u32[shooter + 0x4] != 2 and sx8(i8[0x49854b + u32[shooter + 0x4] * 24]) != 3     # aircraft target; shooter not a SAM Trooper and its type not of class 3 (aircraft) ; 0x42ea68-0x42ea84
        chance = chance - 20                                       ; 0x42ea86
        u32 shooter_type = u32[shooter + 0x4]                      ; 0x42ea89
        if shooter_type == 1 or shooter_type == 22 or shooter_type == 23 or shooter_type == 24     # Laser Squad, Militia, Scout, Colonizer ; 0x42ea89-0x42ea9f
            chance = chance - 15                                   ; 0x42eaa1
        end
    end
end
if chance <= 0 (signed)                                            ; 0x42eaa4-0x42eaa6
    return 0     # a miss, no draw; jumps to the frame exit        ; 0x42eaa8-0x42eaaa
end
if chance >= 100 (signed)                                          ; 0x42eaac-0x42eaaf
    return 1     # a sure hit, no draw; jumps to the frame exit    ; 0x42eab1-0x42eab6
end
u32[0x4d1864] = u32[0x4d1864] * 0x41c64e6d + 0x3039     # battle random seed: x 1,103,515,245 + 12,345, lower 32 bits kept ; 0x42eab8-0x42eac7
u32 random_number = u32[0x4d1864] >> 16     # upper 16 bits of the new seed, 0 to 65,535 ; 0x42eacc-0x42ead1
u32 remainder = random_number mod 100     # unsigned division by 100, remainder kept ; 0x42ead4-0x42eadb
return remainder < chance (unsigned)     # 1 a hit, 0 a miss       ; 0x42eadd-0x42eae2
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                  ; 0x42eae5-0x42eae9
```
