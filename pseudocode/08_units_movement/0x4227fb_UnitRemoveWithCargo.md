# 0x4227fb UnitRemoveWithCargo
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4227fb |
| Name | UnitRemoveWithCargo |
| Range | 0x4227fb-0x422886 139 sha256:963f62f40b6ca3aef3f882ed27af5bf2c2cff8c8fc29dbacee6def604444df81 |
| System | 8 |
| File | 08_units_movement/0x4227fb_UnitRemoveWithCargo.md |
| Status | written |
| Build order | 6 |
| Tracker | 771 |
| Rules | U6 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record) |
| Returns | none (eax is left as the last callee left it) |
| Reads | 0x477d63:text DEBUG.TXT line 'A Deleted unit was not in the Specified territory.'; unit + 6 (u8 type, 0 free record), + 7 (i8 class, 4 Sea Transport, 5 warship), + 0x3c (ptr current territory), + 0x48, + 0x4c, + 0x50 (ptr cargo slots of a ship, or + 0x48 the ship of a carried unit) |
| Writes | the ship's cargo slot and unit + 0x48 through 0x4224a2; the territory's defender (+ 0x76) or invader (+ 0x7a) list, the unit record (cleared) and the free list head 0x477944 through 0x42228d; DEBUG.TXT through 0x430287 |
| Random | none |
| Calls | 0x4227fb UnitRemoveWithCargo; 0x4224a2 UnitLeaveShip; 0x42277d UnitListContainsUnit; 0x42228d UnitListRemoveRecordToFreeList; 0x430287 DebugLogMessageWrite |
| Called by | 0x4227a4 UnitDisband; 0x4227fb UnitRemoveWithCargo; 0x4232da TerritoryCleanUpAfterBattle; 0x42351d TerritoryUnitPlacementCheck; 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x441d98 ColonyLeavesGameApply; 0x4511dc SpyCaughtRollAndRemove; 0x451365 MissionPassResultsApply; 0x45318c ColonyEliminationRemoveEverything |
| Data | units.csv |
| Tests | T3-0x4227fb-01 |

## What it does

Removes a unit (spec U6): a free record (type + 6 = 0) is left alone; a Sea Transport or warship (class 4 or 5) first removes every unit in its 3 cargo slots by calling itself, and a carried unit first leaves its ship (0x4224a2); then the record is taken out of its territory's defender list (+0x76) if there, else its invader list (+0x7a), cleared and put on the free list (0x42228d). In neither list it only writes a DEBUG.TXT line.

## How it is used

The recursion is one level deep: it calls itself only for the units in a ship's cargo slots, which are not ships (only ground units board, F12.2), so the inner call takes the carried-unit path; an empty slot is skipped and a record already freed returns at once. A caught mission unit is removed through it (0x4511dc, 0x451365, F27.6).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4227fb-0x422800
ptr unit = argument 1                                            ; 0x422801
if u8[unit + 0x6] == 0, return     # type 0: the record is free already; jumps to the frame exit ; 0x422804-0x422808
ptr territory = u32[unit + 0x3c]     # the unit's current territory ; 0x42280a
i32 unit_class = sx8(i8[unit + 0x7])                             ; 0x42280d
if unit_class == 5 or unit_class == 4     # warship or Sea Transport ; 0x422811-0x422819
    i32 slot = 0                                                 ; 0x42281b
    while slot < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42282e-0x422831
        if u32[unit + 0x48 + slot * 4] != 0     # cargo slot 0 to 2 holds a unit ; 0x42281d-0x422822
            call 0x4227fb(u32[unit + 0x48 + slot * 4])     # this routine: removes the carried unit, which takes the other branch and leaves the ship ; 0x422824-0x422828
        end
        slot = slot + 1                                          ; 0x42282d
    end
    jump past the else branch                                    ; 0x422833
else
    if u32[unit + 0x48] != 0     # the unit is carried: its ship  ; 0x422835-0x422839
        UnitLeaveShip 0x4224a2(unit)                             ; 0x42283b-0x42283c
    end
end
if UnitListContainsUnit 0x42277d(unit, territory + 0x76) != 0     # in the defenders ; 0x422841-0x42284d
    UnitListRemoveRecordToFreeList 0x42228d(unit, territory + 0x76) ; 0x42284f-0x422854
    return     # jumps to the frame exit                         ; 0x422859
end
if UnitListContainsUnit 0x42277d(unit, territory + 0x7a) != 0     # in the invaders ; 0x42285b-0x422867
    UnitListRemoveRecordToFreeList 0x42228d(unit, territory + 0x7a) ; 0x422869-0x42286e
    return     # jumps to the frame exit                         ; 0x422873
end
DebugLogMessageWrite 0x430287(0x477d63)     # DEBUG.TXT line 'A Deleted unit was not in the Specified territory.'; the record is not freed ; 0x422875-0x42287a
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x42287f-0x422883
```
