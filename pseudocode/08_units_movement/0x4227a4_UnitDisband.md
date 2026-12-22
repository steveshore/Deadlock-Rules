# 0x4227a4 UnitDisband
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4227a4 |
| Name | UnitDisband |
| Range | 0x4227a4-0x4227fb 87 sha256:247077466c974f70c8f6cd51acd5b3aa1e4f584b563fa1cac087621b827774cf |
| System | 8 |
| File | 08_units_movement/0x4227a4_UnitDisband.md |
| Status | written |
| Build order | 7 |
| Tracker | 770 |
| Rules | U6 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (unit record) |
| Returns | none (eax is left as 0x4227fb left it) |
| Reads | unit + 6 (i8 type, 24 Colonizer), + 0x3c (ptr current territory); territory + 0x21 (u8 terrain, 0 ocean), + 0x30 (i16 population) |
| Writes | territory + 0x30 (u16 population, + 100 then cut to the housing room); the territory's workers through 0x4281d3 and 0x42879b; the unit and its cargo removed through 0x4227fb |
| Random | none |
| Calls | 0x43f788 HousingRoomOfTerritory; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x42879b IdleColonistsPutToWork; 0x4227fb UnitRemoveWithCargo |
| Called by | 0x44572c ReceiveUnitDisband; 0x44575c SendUnitDisband; 0x451365 MissionPassResultsApply |
| Data | none |
| Tests |  |

## What it does

Disbands a unit (spec U6), with no refund. A Colonizer (unit type 24) on a land territory (terrain + 0x21 not 0) first adds 100 to that territory's population (16-bit + 0x30), which is then cut to the housing room (0x43f788) when above it, and the territory is re-staffed (0x4281d3) and one idle colonist is put to work by pass 1 (0x42879b(territory, 1, 0, 0, 0)); then the unit, and any units it carries, are removed (0x4227fb).

## How it is used

Run on every machine: the sender 0x44575c sends command 20 and then disbands on its own machine; ReceiveUnitDisband 0x44572c does it on the others; Build Settlement in the second mission pass 0x451365 (F27.6) disbands the Colonizer directly.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4227a4-0x4227a8
ptr unit = argument 1                                            ; 0x4227a9
ptr territory = u32[unit + 0x3c]     # the unit's current territory ; 0x4227ac
if sx8(i8[unit + 0x6]) == 0x18 and u8[territory + 0x21] != 0     # a Colonizer (type 24) on land (terrain 0 is ocean) ; 0x4227af-0x4227bc
    u16[territory + 0x30] = trunc16(u16[territory + 0x30] + 100)     # population, 16-bit, wraps ; 0x4227be
    if HousingRoomOfTerritory 0x43f788(territory) < sx16(i16[territory + 0x30]) (signed) ; 0x4227c3-0x4227cf
        u16[territory + 0x30] = trunc16(HousingRoomOfTerritory 0x43f788(territory))     # cut to the housing room ; 0x4227d1-0x4227d7
    end
    TerritoryWorkersAssignAutomatically 0x4281d3(territory)    ; 0x4227db-0x4227dc
    IdleColonistsPutToWork 0x42879b(territory, 1, 0, 0, 0)     # one idle colonist, pass 1 only ; 0x4227e1-0x4227ea
end
call 0x4227fb(unit)     # removes the unit and any units it carries ; 0x4227ef-0x4227f0
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x4227f5-0x4227f8
```
