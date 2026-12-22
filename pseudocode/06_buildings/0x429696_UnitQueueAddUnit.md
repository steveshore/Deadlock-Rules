# 0x429696 UnitQueueAddUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x429696 |
| Name | UnitQueueAddUnit |
| Range | 0x429696-0x4297cc 310 sha256:608ccc443127717149c49af2a922b57003ea7d056c75c084dadeec1e7a4d1e1c |
| System | 6 |
| File | 06_buildings/0x429696_UnitQueueAddUnit.md |
| Status | written |
| Build order | 12 |
| Tracker | 935 |
| Rules | B8 |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record of the building); player:ptr@[ebp+0xc] (player record of the territory's owner); building:ptr@[ebp+0x10] (building record); type:i32@[ebp+0x14] (unit type 1 to 24) |
| Returns | i32@eax -1 when the building is not of the unit's family, every one of the 4 places is taken, or a Colonizer finds 100 colonists or fewer; else the result bits of BuildingOrUnitPay 0x443aec: 0 all paid, 0x1 too few credits or 0x1000 technology not known (unit not queued), other bits materials short (unit queued); callers treat any bit of 0xf001 as refused |
| Reads | 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x498540:u32 unit table bytes 0-3 name pointer (24-byte records); 0x4dd920:i32 local player; building + 0x5 (i8 family), + 0x23 + place (u8 queued unit type, 0 = empty); territory + 0x20 (i8 owner), + 0x30 (i16 population) |
| Writes | building + 0x5c + 0x2c x place (44-byte paid record of the place, set to 0 by memset and then filled by 0x443aec), + 0x28 + 2 x place (u16 labor left: the unit's labor, or 0xffff while materials are short), + 0x23 + place (u8 unit type); territory + 0x30 (u16 population, - 100 for a Colonizer) |
| Random | none |
| Calls | 0x45f34c; 0x429547 PriceOfUnitType; 0x443aec BuildingOrUnitPay; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x4436ef NotEnoughStuffBoxShow |
| Called by | 0x4298d5 UnitQueueBuildUnits; 0x445af8 ReceiveQueueUnit; 0x445b6b SendQueueUnit |
| Data | units.csv; buildings.csv |
| Tests |  |

## What it does

Queues a unit in the first free of a building's 4 queue places (spec B8, command 23): the building's family must match the unit's class (aircraft 8, Sea Transport and warship 7, Command Corps, Scout and Colonizer 9, warhead 10, any other class 4 factories), and a Colonizer needs a population of 101 or more; then the unit's cost (0x429547) is paid with BuildingOrUnitPay 0x443aec into the place's paid record. When paid, the place gets the type and labor left = the unit's labor (or -1 when materials are still short), and a Colonizer takes 100 colonists (16-bit, wraps) and runs the automatic assignment 0x4281d3; when refused and the owner is the local player, 0x4436ef shows what is missing.

## How it is used

Called by the command 23 receiver 0x445af8 (which logs 'Illegal Queue Unit Sent!' on a refusal), by the computer players' sender 0x445b6b (sends command 23 only when no bit of 0xf001 is set), and by the turn's unit step 0x4298d5 to queue a finished unit again in a circular queue.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx; push esi; push edi ; 0x429696-0x42969e
# territory = argument 1 (territory record), player = argument 2 (player record of the owner); both are read from the frame where used
i32 type = argument 4     # unit type                        ; 0x42969f
ptr building = argument 3     # building record              ; 0x4296a2
i32 family = 4     # factories: classes 0, 1 infantry, 2 artillery, 10 fortification and any other ; 0x4296a5
i32 class = sx8(i8[0x49854b + type * 24])     # unit table byte 11, class (24-byte records from 0x498540) ; 0x4296aa-0x4296ad
i32 result = -1     # local_0x4                              ; 0x4296b5
if class == 3     # aircraft                                 ; 0x4296bc-0x4296bf
{
    family = 8     # Airport, Military Airbase               ; 0x4296d0-0x4296d5
}
else if class - 4 < 2 (unsigned)     # 4 Sea Transport, 5 warship ; 0x4296c1-0x4296c5
{
    family = 7     # Shipyard, Hydroport                     ; 0x4296de-0x4296e3
}
else if class - 6 < 3 (unsigned)     # 6 Command Corps, 7 Scout, 8 Colonizer ; 0x4296c7-0x4296ca
{
    family = 9     # City Center                             ; 0x4296e5
}
else if class == 9     # warhead (the flags of the subtraction at 0x4296c7) ; 0x4296cc
{
    family = 10     # missile buildings                      ; 0x4296d7-0x4296dc
}
else
{
    keep family = 4     # the jump past the cases            ; 0x4296ce
}
if sx8(i8[building + 0x5]) != family, go to done     # building family: not the unit's kind of building, result -1 ; 0x4296ea-0x4296f0
i32 place = 0     # queue place 0 to 3                       ; 0x4296f6
while place < 4 (signed)     # tested at the end of each pass; the first test would always pass ; 0x4297b7-0x4297ba
{
    if u8[building + 0x23 + place] == 0     # the first free place ; 0x4296f8-0x4296fd
    {
        call 0x45f34c(building + 0x5c + place * 0x2c, 0, 0x2c)     # memset: the place's 44-byte paid record (credits, materials gathered) to 0; cdecl ; 0x429703-0x429715
        if type == 24 and sx16(i16[argument 1 + 0x30]) < 101 (signed), go to done     # a Colonizer needs more than 100 colonists (territory population); result -1 ; 0x429718-0x429725
        call 0x429547(argument 2, type, address of cost)     # i32 cost[13] at local_0x38: cost[0] labor, cost[1] credits, cost[2] to cost[11] materials, cost[12] technology ; 0x42972b-0x429733
        result = BuildingOrUnitPay 0x443aec(argument 2, argument 1, address of cost, building + 0x5c + place * 0x2c)     # player, territory, cost, the place's paid record ; 0x429738-0x429750
        if (result & 0xf001) == 0     # paid: technology known and enough credits ; 0x429753-0x429758
        {
            if result == 0     # every material is in        ; 0x42975a-0x42975e
            {
                u16[building + 0x28 + place * 2] = trunc16(cost[0])     # labor left = the unit's labor ; 0x429760-0x429769
            }
            else
            {
                u16[building + 0x28 + place * 2] = 0xffff     # labor left -1: labor waits until the materials are in ; 0x42976b
            }
            u8[building + 0x23 + place] = trunc8(type)       ; 0x429772-0x429774
            if type == 24     # Colonizer                    ; 0x429778-0x42977b
            {
                u16[argument 1 + 0x30] = trunc16(u16[argument 1 + 0x30] - 100)     # the Colonizer takes 100 colonists ; 0x42977d-0x429780
                TerritoryWorkersAssignAutomatically 0x4281d3(argument 1) ; 0x429785-0x429788
            }
            go to done                                       ; 0x42978d
        }
        else
        {
            if sx8(i8[argument 1 + 0x20]) == i32[0x4dd920] local_player     # the territory's owner is the local player ; 0x42978f-0x42979c
            {
                call 0x4436ef(u32[0x498540 + type * 24], result, address of cost)     # unit table bytes 0-3, name; the box that lists what is missing ; 0x42979e-0x4297af
            }
            go to done                                       ; 0x4297b4
        }
    }
    place = place + 1                                        ; 0x4297b6
}
# no free place: result -1
done: return result                                          ; 0x4297c0
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x4297c3-0x4297c9
```
