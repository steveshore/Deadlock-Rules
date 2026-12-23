# 0x422656 UnitCreateInTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422656 |
| Name | UnitCreateInTerritory |
| Range | 0x422656-0x42277d 295 sha256:5917431d0a699db0bc69ec2ee4e18afd74e317179b7ff8aaf142404d84f9e114 |
| System | 8 |
| File | 08_units_movement/0x422656_UnitCreateInTerritory.md |
| Status | written |
| Build order | 6 |
| Tracker | 768 |
| Rules | F12.3 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record the unit appears in); owner:i32@[ebp+0xc] (player number of the unit's colony); unit_type:i32@[ebp+0x10] (unit type 1 to 24, unit table record number) |
| Returns | ptr@eax the new unit record, or 0 when the territory has no room for the type (0x422521) or no unit record is free (0x422204) |
| Reads | 0x49854b:i8 unit table byte 11 class (table 0x498540 + 0xb, 24-byte records); 0x498550:u8 unit table byte 16 move points (table 0x498540 + 0x10, 24-byte records); 0x571da6:u16 unit and building number counters, value per player (0x571da4 + 2 + 2 x owner; index by the territory's owner); 0x4a14ec:ptr unit type name strings (one pointer per unit type); 0x4a1068:ptr race name strings (one pointer per race); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x477d59:text format '%s %s #%d'; territory + 0x20 (i8 owner) |
| Writes | 0x571da6:u16 the territory owner's number counter (0x571da4 + 2 + 2 x owner), raised by 1; unit + 0 (u16 number), + 2 (u16 0), + 6 (u8 type), + 7 (u8 class), + 8 (u8 owner), + 0xa (u8 move points), + 0xb (name text, 24 bytes), + 0x24 (u8 battle order 0), + 0x25 (u8 mission 0), + 0x26 (u8 retreat setting 100), + 0x28 (u16 experience 0), + 0x2a (u16 rank 0), + 0x36 (u16 task force 0), + 0x38 (ptr start-of-turn territory), + 0x3c (ptr current territory), + 0x40 (ptr came-from territory); the territory's defender (+ 0x76) or invader (+ 0x7a) list and the free list head 0x477944, through 0x422204 |
| Random | none |
| Calls | 0x422521 TerritoryHasRoomForUnitType; 0x422204 UnitListAddRecordFromFreeList; 0x461e8c; 0x45f4c4 |
| Called by | 0x427fc0 SkirineenMercenaryPurchaseApply; 0x4298d5 UnitQueueBuildUnits; 0x4414c8 HomeSettlementSetup |
| Data | units.csv; strings.json |
| Tests |  |

## What it does

Makes a new unit of the given type and colony in a territory (spec F12.3): when the territory has room (0x422521) it takes a free unit record (0x422204) into the defenders (+0x76) when the territory's owner is the unit's colony, else into the invaders (+0x7a). The unit gets the next number of the territory owner's counter (0x571da6), its type, class, owner and full move points from the unit table, battle order 0, no mission, retreat 100, experience, rank and task force 0, the name '<race> <unit type> #n' (n the number's low 10 bits, cut to 24 bytes) and the territory as its start-of-turn, current and came-from territory.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10c; push ebx; push esi; push edi ; 0x422656-0x422661
i32 unit_type = argument 3     # 0 to 24, unit table record number ; 0x422662
ptr territory = argument 1                                       ; 0x422665
ptr unit = 0                                                     ; 0x422668
i32 unit_class = sx8(i8[0x49854b + unit_type * 24])     # unit table byte 11 class ; 0x42266a-0x422675
if sx8(i8[territory + 0x20]) == argument 2     # the territory's owner is the new unit's colony ; 0x422678-0x42267f
    ptr list_head = territory + 0x76     # defenders             ; 0x422689-0x42268c
else
    list_head = territory + 0x7a     # invaders                  ; 0x422681-0x422687
end
ptr home = territory                                             ; 0x42268f
if TerritoryHasRoomForUnitType 0x422521(home, unit_type) != 0    ; 0x422692-0x42269d
    unit = UnitListAddRecordFromFreeList 0x422204(list_head)     # 0 when no record is free ; 0x4226a3-0x4226ab
    if unit != 0                                                 ; 0x4226ad-0x4226af
        i32 counter_owner = sx8(i8[territory + 0x20])     # the territory's owner, -1 for none ; 0x4226b5
        u16[0x571da6 + counter_owner * 2] = trunc16(u16[0x571da6 + counter_owner * 2] + 1)     # unit and building number counter of that colony ; 0x4226b9
        u16[unit + 0x0] = u16[0x571da6 + counter_owner * 2]     # the unit's number ; 0x4226c1-0x4226c9
        u16[unit + 0x2] = 0                                      ; 0x4226cc
        u8[unit + 0x6] = trunc8(unit_type)     # type             ; 0x4226d2-0x4226d4
        u8[unit + 0x7] = trunc8(unit_class)     # class           ; 0x4226d7-0x4226da
        u8[unit + 0x8] = trunc8(argument 2)     # owner           ; 0x4226dd-0x4226e0
        u8[unit + 0xa] = u8[0x498550 + unit_type * 24]     # move points: unit table byte 16 ; 0x4226e3-0x4226ed
        u8[unit + 0x24] = 0     # battle order Attack Normal      ; 0x4226f0
        u16[unit + 0x36] = 0     # task force                     ; 0x4226f4
        u16[unit + 0x28] = 0     # experience                     ; 0x4226fa
        u16[unit + 0x2a] = 0     # rank                           ; 0x422700
        u8[unit + 0x25] = 0     # no mission                      ; 0x422706
        u8[unit + 0x26] = 100     # retreat setting               ; 0x42270a
        u32 name_number = zx16(u16[unit + 0x0]) & 0x3ff     # low 10 bits of the number ; 0x42270e-0x422716
        ptr type_name = u32[0x4a14ec + unit_type * 4]     # unit type name string ; 0x422717
        ptr race_name = u32[0x4a1068 + sx8(i8[0x4ed50e + sx8(i8[unit + 0x8]) * 0x25e]) * 4]     # race name string of the owner's race (player record + 2) ; 0x42271e-0x422730
        call 0x461e8c(address of the 256-byte local text [ebp - 0x10c], 0x477d59, race_name, type_name, name_number)     # writes '%s %s #%d' into the local text; cdecl ; 0x422737-0x422748
        call 0x45f4c4(unit + 0xb, address of the 256-byte local text [ebp - 0x10c], 0x18)     # copies the name, at most 24 bytes, the rest of the 24 filled with 0; cdecl ; 0x42274b-0x42275d
        u32[unit + 0x38] = home     # start-of-turn territory            ; 0x422760-0x422763
        u32[unit + 0x40] = home     # came-from territory (move path)         ; 0x422766-0x422769
        u32[unit + 0x3c] = home     # current territory           ; 0x42276c-0x42276f
    end
end
return unit                                                      ; 0x422772
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc  ; 0x422774-0x42277a
```
