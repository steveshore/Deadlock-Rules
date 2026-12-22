# 0x4232da TerritoryCleanUpAfterBattle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4232da |
| Name | TerritoryCleanUpAfterBattle |
| Range | 0x4232da-0x42351d 579 sha256:c8777643eebf9104619f92e6c779b180bcc8732838e1b2269a4bb670d3e2f469 |
| System | 2 |
| File | 02_turn_flow/0x4232da_TerritoryCleanUpAfterBattle.md |
| Status | written |
| Build order | 10 |
| Tracker | 784 |
| Rules | F23.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | 0x498540:ptr unit table name pointers (24-byte records); 0x498550:u8 unit table move points (table + 0x10); 0x56545e:unit records, 560 of 0x5c bytes, to 0x571d9e; territory + 0x76 (ptr first defender), + 0x7a (ptr first invader), + 0x20 (u8 owner), + 0x6d (7 x i8 refuel mark per player), + 0x30 (u16 population); unit + 0x54 (ptr next), + 6 (i8 type), + 7 (i8 class), + 8 (i8 owner), + 0xb (name), + 0x2c (i16 damage), + 0x3c (ptr territory) |
| Writes | unit + 2 (u16 covert hit mark), + 0xa (u8 move points left), + 0x38 (ptr start territory), + 0x40 (ptr came-from territory), + 0x25 (u8 mission = 10, Repair); territory unit lists through 0x422318 and 0x4227fb; the territory's owner through 0x441f8e |
| Random | none |
| Calls | 0x423038 InvadersHoldOpenUnitOfOtherColony; 0x422ff1 UnitIsOnCovertMission; 0x422318 UnitListMoveUnit; 0x465a85; 0x430287 DebugLogMessageWrite; 0x4227fb UnitRemoveWithCargo; 0x437021 EventMessagePost; 0x4230a7 ColonyHasGroundOrSeaUnitInTerritory; 0x441f8e TerritoryOwnerChange; 0x42306f TerritoryShrineAndArtifactCheck |
| Called by | 0x441fd2 TerritoriesRefreshAtEndOfTurn |
| Data | units.csv |
| Tests |  |

## What it does

Tidies one territory's unit lists after the turn's battles, then resets every unit for the next turn (spec F23.4 .200254). It runs four passes in order:

1. If InvadersHoldOpenUnitOfOtherColony 0x423038 says an invader of another colony that is not on a covert mission is present, each defender (territory + 0x76) that is on a covert mission (0x422ff1, missions 1 to 6) moves to the invaders list (0x422318); every other defender is removed (0x4227fb). Before removing a defender whose class (unit + 7) is not 9 (warhead) the routine writes the DEBUG.TXT line "Illegal Defender in ResetUnits!  %s: %s" (unit type name, unit name; 0x430287).
2. Each invader (territory + 0x7a): an aircraft (class 3) not on a covert mission crashes when the territory's refuel mark for its owner (signed byte territory + 0x6d + owner) is greater than its unit type (signed byte unit + 6): message 28 to the owner with the unit's name and the territory (0x437021), and the unit is removed. Any other invader, covert ones included, moves to the defenders when its colony has a ground or sea unit there (ColonyHasGroundOrSeaUnitInTerritory 0x4230a7) or already owns the territory; if the territory had another owner it changes hands (TerritoryOwnerChange 0x441f8e), and after the first change of hands in this call the territory is checked (0x42306f: native shrine message 59, artifact find).
3. Each defender: an aircraft crashes in the same way, covert or not. An aircraft that does not crash moves to the invaders unless its colony has a ground or sea unit there, or the territory has colonists (population, 16-bit + 0x30, not 0) and belongs to the aircraft's colony. Then any defender on a covert mission whose colony does not own the territory and has no ground or sea unit there moves to the invaders. For an aircraft already moved by the rule before, this second move finds no unit in the defenders list and only writes the DEBUG.TXT line "Re-Linking an invalid ARMY." (0x422318).
4. Every one of the 560 unit records (0x56545e, 0x5c bytes each, free records included): a unit with damage (signed 16-bit + 0x2c) of 100 or more gets the DEBUG.TXT line "Damaged Unit not Dead!" and is removed. Otherwise its covert hit mark (+ 2, 16-bit) is set to 0, or 1 when it is on a covert mission; its move points left (+ 0xa) are set to the unit table's move points (byte 16 of its type's record); its start territory (+ 0x38) and came-from territory (+ 0x40) are set to its territory (+ 0x3c); and a damaged unit not on a covert mission is put on Repair (mission + 0x25 = 10).

The list walks save each unit's next pointer (+ 0x54) before handling it, since a move or removal relinks it.

## How it is used

Called only by TerritoriesRefreshAtEndOfTurn 0x441fd2, for each territory from 1 up, when its argument is 0 (not when a save is loaded). Pass 4 is not limited to the territory, so all units are reset once per territory in that loop; only the last run counts for units, except that a unit's covert hit mark and move points are the same each time.

## Pseudocode

```
frame push ebp; mov ebp, esp; reserve 0x54 bytes (text buffer at ebp - 0x54); push ebx, esi, edi ; 0x4232da-0x4232e2
ptr territory = argument 1                                      ; 0x4232e3
i32 changed_hands = 0                                           ; 0x4232e6-0x4232e8
# pass 1: hostile invaders remain
if call 0x423038(territory) == 0, go to invaders     # InvadersHoldOpenUnitOfOtherColony ; 0x4232eb-0x4232f3
ptr unit = u32[territory + 0x76]     # first defender           ; 0x4232f5
if unit == 0, go to invaders                                    ; 0x4232f8-0x4232fa
defender_loop: ptr next = u32[unit + 0x54]                      ; 0x4232fc
if call 0x422ff1(unit) != 0     # on a covert mission           ; 0x4232ff-0x423307
    call 0x422318(unit, territory, territory + 0x76, territory + 0x7a)     # move from defenders to invaders ; 0x423309-0x423313
    go to defender_next                                         ; 0x423318
end
if sx8(i8[unit + 7]) class != 9     # not a warhead             ; 0x42331a-0x423321
    call wsprintfA 0x465a85(text at ebp - 0x54, 0x477d96 "Illegal Defender in ResetUnits!  %s: %s", u32[0x498540 + sx8(i8[unit + 6]) * 24] type name, unit + 0xb name) ; 0x423323-0x423343
    DebugLogMessageWrite 0x430287(text at ebp - 0x54)     # DEBUG.TXT line ; 0x423346-0x42334a
end
call 0x4227fb(unit)     # remove the unit and its cargo         ; 0x42334f-0x423350
defender_next: unit = next                                      ; 0x423355
if unit != 0, go to defender_loop                               ; 0x423357-0x423359
# pass 2: invaders
invaders: unit = u32[territory + 0x7a]                          ; 0x42335b
if unit == 0, go to defenders                                   ; 0x42335e-0x423360
invader_loop: next = u32[unit + 0x54]                           ; 0x423366
if call 0x422ff1(unit) != 0, go to invader_stays_or_joins     # covert: no crash test ; 0x423369-0x423371
if sx8(i8[unit + 7]) class != 3, go to invader_stays_or_joins   ; 0x423373-0x42337a
if i8[territory + 0x6d + sx8(i8[unit + 8]) owner] refuel_mark <= i8[unit + 6] type (signed), go to invader_stays_or_joins ; 0x42337c-0x423387
EventMessagePost 0x437021(sx8(i8[unit + 8]) owner, 28, unit + 0xb name, territory, 0, 0)     # post message 28, aircraft crashed ; 0x423389-0x423399
call 0x4227fb(unit)                                             ; 0x42339e-0x42339f
go to invader_next                                              ; 0x4233a4
invader_stays_or_joins: if call 0x4230a7(territory, sx8(i8[unit + 8]) owner) != 0, go to join     # ColonyHasGroundOrSeaUnitInTerritory ; 0x4233a6-0x4233b3
if u8[territory + 0x20] owner != u8[unit + 8] owner, go to invader_next ; 0x4233b5-0x4233bb
join: call 0x422318(unit, territory, territory + 0x7a, territory + 0x76)     # move from invaders to defenders ; 0x4233bd-0x4233c7
if u8[territory + 0x20] owner == u8[unit + 8] owner, go to invader_next ; 0x4233cc-0x4233d2
call 0x441f8e(territory, sx8(i8[unit + 8]) owner)     # TerritoryOwnerChange ; 0x4233d4-0x4233da
if changed_hands != 0, go to invader_next                       ; 0x4233df-0x4233e3
call 0x42306f(territory)     # shrine message 59, artifact find ; 0x4233e5-0x4233e6
changed_hands = 1                                               ; 0x4233eb
invader_next: unit = next                                       ; 0x4233f2
if unit != 0, go to invader_loop                                ; 0x4233f4-0x4233f6
# pass 3: defenders
defenders: unit = u32[territory + 0x76]                         ; 0x4233fc
if unit == 0, go to all_units                                   ; 0x4233ff-0x423401
defender_loop_2: next = u32[unit + 0x54]                        ; 0x423407
if sx8(i8[unit + 7]) class != 3, go to covert_test              ; 0x42340a-0x423411
if i8[territory + 0x6d + sx8(i8[unit + 8]) owner] refuel_mark <= i8[unit + 6] type (signed), go to aircraft_stays ; 0x423413-0x42341e
EventMessagePost 0x437021(sx8(i8[unit + 8]) owner, 28, unit + 0xb name, territory, 0, 0)     # post message 28 ; 0x423420-0x423430
call 0x4227fb(unit)                                             ; 0x423435-0x423436
go to defender_next_2                                           ; 0x42343b
aircraft_stays: if call 0x4230a7(territory, sx8(i8[unit + 8]) owner) != 0, go to covert_test ; 0x42343d-0x42344a
if u16[territory + 0x30] population == 0, go to aircraft_leaves ; 0x42344c-0x423451
if u8[territory + 0x20] owner == u8[unit + 8] owner, go to covert_test ; 0x423453-0x423459
aircraft_leaves: call 0x422318(unit, territory, territory + 0x76, territory + 0x7a)     # move to invaders ; 0x42345b-0x423465
covert_test: if call 0x422ff1(unit) == 0, go to defender_next_2 ; 0x42346a-0x423472
if u8[territory + 0x20] owner == u8[unit + 8] owner, go to defender_next_2 ; 0x423474-0x42347a
if call 0x4230a7(territory, sx8(i8[unit + 8]) owner) != 0, go to defender_next_2 ; 0x42347c-0x423489
call 0x422318(unit, territory, territory + 0x76, territory + 0x7a)     # move to invaders (a unit already moved: DEBUG.TXT line only) ; 0x42348b-0x423495
defender_next_2: unit = next                                    ; 0x42349a
if unit != 0, go to defender_loop_2                             ; 0x42349c-0x42349e
# pass 4: every unit record
all_units: unit = 0x56545e; go to unit_test                     ; 0x4234a4-0x4234a9
unit_loop: if i16[unit + 0x2c] damage < 100 (signed), go to reset ; 0x4234ab-0x4234b0
DebugLogMessageWrite 0x430287(0x477dbe "Damaged Unit not Dead!")     # DEBUG.TXT line ; 0x4234b2-0x4234b7
call 0x4227fb(unit)                                             ; 0x4234bc-0x4234bd
go to unit_next                                                 ; 0x4234c2
reset: u16[unit + 2] covert_hit_mark = 0                        ; 0x4234c4
if call 0x422ff1(unit) != 0, u16[unit + 2] covert_hit_mark = 1  ; 0x4234ca-0x4234d4
u8[unit + 0xa] moves_left = u8[0x498540 + sx8(i8[unit + 6]) type * 24 + 0x10] moves ; 0x4234da-0x4234e8
u32[unit + 0x40] came_from_territory = u32[unit + 0x3c] territory     ; 0x4234eb-0x4234ee
u32[unit + 0x38] start_territory = u32[unit + 0x3c] territory   ; 0x4234f1
if u16[unit + 0x2c] damage == 0, go to unit_next                ; 0x4234f4-0x4234f9
if call 0x422ff1(unit) == 0, u8[unit + 0x25] mission = 10     # Repair ; 0x4234fb-0x423505
unit_next: unit = unit + 0x5c                                   ; 0x423509
unit_test: if unit < 0x571d9e (unsigned), go to unit_loop       ; 0x42350c-0x423512
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 4           ; 0x423514-0x42351a
```
