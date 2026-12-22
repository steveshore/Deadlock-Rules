# 0x4297cc UnitQueueRemoveUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4297cc |
| Name | UnitQueueRemoveUnit |
| Range | 0x4297cc-0x42984c 128 sha256:c304ab9b027f05ffface73bac0a03774a5743a3e45a9c6fb3cbbbecad887c715 |
| System | 6 |
| File | 06_buildings/0x4297cc_UnitQueueRemoveUnit.md |
| Status | written |
| Build order | 2 |
| Tracker | 936 |
| Rules | B8 |
| Arguments | stdcall ret 0x10; territory:ptr@[ebp+8] (territory record of the building); player:ptr@[ebp+0xc] (player record of the owner); building:ptr@[ebp+0x10] (building record); place:i32@[ebp+0x14] (queue place 0 to 3) |
| Returns | i32@eax 1 when the place held a unit and it was removed, 0 when the place was empty |
| Reads | building + 0x23 + place (i8 unit type, 0 = empty), + 0x5c + 0x2c x place + 4 x resource (i16 material gathered for the unit, resources 1 to 10); player + 0xc (i32 credits); territory + 0x3a + 4 x resource (i32 stockpiles), + 0x30 (u16 population) |
| Writes | player + 0xc (i32 credits, the unit's credit cost added back); territory + 0x3a + 4 x resource (i32 stockpiles of resources 1 to 10, the gathered materials added); territory + 0x30 (u16 population, + 100 for a Colonizer); building + 0x23 + place (u8 unit type = 0, then 0x42984c moves the places behind up) |
| Random | none |
| Calls | 0x429547 PriceOfUnitType; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x42984c UnitQueueCloseGaps |
| Called by | 0x445bb1 ReceiveRemoveUnitFromQueue; 0x445c07 SendRemoveUnitFromQueue |
| Data | none |
| Tests |  |

## What it does

Removes the unit in one queue place (spec B8, command 24): when the place holds a unit type, the unit's credit cost is worked out again (0x429547) and added to the player's credits, the materials gathered for it (resources 1 to 10, 16-bit each) go into the territory's stockpile, a Colonizer (type 24) gives back 100 colonists and runs the automatic assignment (0x4281d3), and the place is emptied and the queue closed up (0x42984c). The population add is 16-bit and wraps; the credits and stockpile adds are 32-bit.

## How it is used

Called by the command 24 receiver 0x445bb1 (place from command + 0x14) and by the sender 0x445c07, which removes the unit locally after sending the command (Remove in the Building Production screen, 0x457318).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi; push edi ; 0x4297cc-0x4297d4
i32 place = argument 4     # queue place 0 to 3             ; 0x4297d5
ptr building = argument 3                                    ; 0x4297d8
ptr territory = argument 1                                   ; 0x4297db
if u8[building + 0x23 + place] == 0     # no unit in this place ; 0x4297de-0x4297e3
{
    return 0                                                 ; 0x429841
}
# i32 cost[13] at local_0x34: cost[0] at ebp - 0x34, cost[1] (credits) at ebp - 0x30
call 0x429547(argument 2 player, sx8(i8[building + 0x23 + place]), address of cost)     # unit cost of the queued type, worked out again ; 0x4297e5-0x4297f2
ptr player = argument 2                                      ; 0x4297f7
u32[player + 0xc] = u32[player + 0xc] + cost[1]     # credits given back ; 0x4297fa-0x4297fd
i32 resource = 1                                             ; 0x429800
while resource < 11 (signed)     # resources 1 to 10; tested at the end of each pass; the first test would always pass ; 0x429815-0x429818
{
    u32[territory + 0x3a + resource * 4] = u32[territory + 0x3a + resource * 4] + sx16(i16[building + 0x5c + place * 0x2c + resource * 4])     # stockpile += material gathered for the unit ; 0x429805-0x429810
    resource = resource + 1                                  ; 0x429814
}
if sx8(i8[building + 0x23 + place]) == 24     # Colonizer   ; 0x42981a-0x429822
{
    u16[territory + 0x30] = trunc16(u16[territory + 0x30] + 100)     # the 100 colonists come back ; 0x429824
    call 0x4281d3(territory)     # automatic assignment     ; 0x429829-0x42982a
}
u8[building + 0x23 + place] = 0                              ; 0x42982f
call 0x42984c(building)     # UnitQueueCloseGaps: the units behind move up ; 0x429834-0x429835
return 1                                                     ; 0x42983a-0x42983f
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x429843-0x429849
```
