# 0x422521 TerritoryHasRoomForUnitType
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422521 |
| Name | TerritoryHasRoomForUnitType |
| Range | 0x422521-0x422656 309 sha256:f17b00ca2fa96e0778d0265f72c33b640788700cbbabbee47fce508c04d4a824 |
| System | 8 |
| File | 08_units_movement/0x422521_TerritoryHasRoomForUnitType.md |
| Status | written |
| Build order | 1 |
| Tracker | 767 |
| Rules | F12.2 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); unit_type:i32@[ebp+0xc] (unit type 0 to 24, unit table record number) |
| Returns | i32@eax 0 when there is no room; else 1, or, for a ground unit at sea, the record address of the Sea Transport found (not 0) |
| Reads | 0x49854b:i8 unit table byte 11 class (table 0x498540 + 0xb, 24-byte records); 0x498551:i8 unit table byte 17 move type (table 0x498540 + 0x11, 24-byte records); 0x477970:u8 92 zero bytes (blank unit record for the sea category); 0x4779cc:u8 92 zero bytes (blank unit record for the land category); 0x498530:i32 sea stack limits, 4 categories; 0x498520:i32 land stack limits, 4 categories; territory + 0x21 (u8 terrain, 0 ocean), + 0x76 (ptr first defender); unit + 0x54 (ptr next unit) |
| Writes | none |
| Random | none |
| Calls | 0x428d9a FinishedBuildingOfFamilyFind; 0x4223ae SeaTransportWithFreeSlotFind; 0x430b7a SeaStackCategoryOfUnit; 0x430dea LandStackCategoryOfUnit |
| Called by | 0x41d926 ComputerTaskForceGroundMembersHaveRoomInTerritoryCheck; 0x422656 UnitCreateInTerritory; 0x422886 UnitMoveToTerritory; 0x4229fb RouteSearchStep; 0x422c72 RouteStepTowardDestination; 0x427018 MercenaryLandingTerritoriesMark; 0x42922b DefaultLaunchOceanOfTerritory; 0x42bb67 BattleUnitRetreatTerritoryChoose |
| Data | units.csv; formula_tables.json#tables.unit_limit_land; formula_tables.json#tables.unit_limit_ocean |
| Tests |  |

## What it does

Says whether a unit of the given type fits into a territory (spec F12.2 .224424): a warhead (class 9) needs a finished missile building (family 10, 0x428d9a); a ground unit (move type 1) entering an ocean territory needs a Sea Transport with a free cargo slot among the defenders (0x4223ae, which returns that transport); a ship (move type 2) never fits on land. Otherwise the defenders (+0x76) of the unit type's stack category (sea 0x430b7a, land 0x430dea, worked out from a blank unit record carrying the type's class) are counted, and there is room while the count is below the category's limit (0x498530 sea 3, 9, 3, 4; 0x498520 land 4, 2, 3, 4), compared signed.

## How it is used

Callers test the result for 0 only; through 0x4223ae the answer for a ground unit at sea depends on the unit computer code is moving (0x477928).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xbc; push ebx, esi, edi ; 0x422521-0x42252c
i32 unit_type = argument 2                                       ; 0x42252d
ptr territory = argument 1                                       ; 0x422530
ptr unit = u32[territory + 0x76]     # first defender            ; 0x422533
if sx8(i8[0x49854b + unit_type * 24]) class == 9     # warhead, unit table byte 11 ; 0x422536-0x422544
    if FinishedBuildingOfFamilyFind 0x428d9a(territory, 10, 0) == -1, return 0     # no finished missile building (family 10) ; 0x422546-0x422555
end
if u8[territory + 0x21] terrain == 0 and sx8(i8[0x498551 + unit_type * 24]) move_type == 1     # ground unit into an ocean territory, unit table byte 17 ; 0x42255a-0x42256c
    return call 0x4223ae(unit)     # the first Sea Transport from the first defender on that has a free cargo slot (address of its record), or 0 ; 0x42256e-0x422574
end
if u8[territory + 0x21] != 0 and sx8(i8[0x498551 + unit_type * 24]) move_type == 2, return 0     # a ship never enters land ; 0x422579-0x422591
if u8[territory + 0x21] == 0     # ocean territory            ; 0x422596-0x42259a
    i32 sea_count = 0                                            ; 0x42259c
    u8 sea_model_unit[0x5c] = copy of the 92 zero bytes at 0x477970     # blank unit record at [ebp - 0x60], esi and edi saved and restored around the copy ; 0x42259e-0x4225b0
    sea_model_unit[7] = u8[0x49854b + unit_type * 24]     # class of the unit type into the blank record's class byte ; 0x4225b1-0x4225bb
    i32 sea_category = call 0x430b7a(address of sea_model_unit)     # sea category of the class, 0 to 3 ; 0x4225be-0x4225c7
    while unit != 0     # first test before the loop, then at the end of each pass ; 0x4225c9-0x4225cb, 0x4225db-0x4225dd
        if call 0x430b7a(unit) == sea_category, sea_count = sea_count + 1    ; 0x4225cd-0x4225d7
        unit = u32[unit + 0x54]     # next unit                  ; 0x4225d8
    end
    return sea_count < i32[0x498530 + sea_category * 4] (signed) ? 1 : 0     # sea stack limit of the category ; 0x4225df-0x4225ec
end
i32 land_count = 0     # land territory, kept at [ebp - 4]             ; 0x4225ee-0x4225f0
u8 land_model_unit[0x5c] = copy of the 92 zero bytes at 0x4779cc     # blank unit record at [ebp - 0xbc], edi saved and restored around the copy ; 0x4225f3-0x422606
land_model_unit[7] = u8[0x49854b + unit_type * 24]     # class of the unit type ; 0x422607-0x422611
i32 land_category = call 0x430dea(address of land_model_unit)     # land category of the class, 0 to 3 ; 0x422617-0x422623
while unit != 0     # first test before the loop, then at the end of each pass ; 0x422625-0x422627, 0x422639-0x42263b
    if call 0x430dea(unit) == land_category, land_count = land_count + 1        ; 0x422629-0x422633
    unit = u32[unit + 0x54]     # next unit                      ; 0x422636
end
return i32[0x498520 + land_category * 4] > land_count (signed) ? 1 : 0     # land stack limit of the category ; 0x42263d-0x42264a
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 8            ; 0x42264d-0x422653
```
