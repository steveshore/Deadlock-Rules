# 0x418e72 LaborMinisterWantedBuildingsPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418e72 |
| Name | LaborMinisterWantedBuildingsPlace |
| Range | 0x418e72-0x418f43 209 sha256:9eab2ebd654888ecb151f03922f7341864ba98bb2ab62fe977e3f5ca59ad1651 |
| System | 12 |
| File | 12_computer_players/0x418e72_LaborMinisterWantedBuildingsPlace.md |
| Status | written |
| Build order | 25 |
| Tracker | 596 |
| Rules | F33.13 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6, the index of the short-of-food mark); slot:ptr@[ebp+0xc] (the Labor minister's slot, player record + 0x5a + 0x56 x 5) |
| Returns | none |
| Reads | 0x4b587c:u8 Labor's wanted-building list, building type of an entry (6-byte entries, + 0); 0x4b587e:u32 Labor's wanted-building list, territory of an entry (+ 2; 0 for anywhere); 0x4b58c4:u32 count of Labor's wanted-building list; 0x4b58c8:u32 Labor's short-of-food mark, one per player (set by the follow-up 0x41970e); 0x4b5870:ptr the Labor minister's current player record (set by 0x419696); 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4); 0x4b4d60:the colony's territory list ring, first entry (the address is used as a number, passed to 0x418e08); slot + 0x42 (i16 labor, workers given) |
| Writes | slot + 0x44 (i16 wanted building type: each entry's type in turn, the last one listed at the end) |
| Random | none |
| Calls | 0x418e08 LaborMinisterWorkerRoomOfFamily; 0x41372f ComputerPlayerMinisterBuildingPlace |
| Called by | 0x419696 LaborMinisterOrders |
| Data | buildings.csv |
| Tests |  |

## What it does

Places each building on Labor's wanted list (spec F33.13 .309867) with 0x41372f, purpose 12 (food) for a farm (family 1) and 0 otherwise, after writing its type to the slot's wanted building; an entry with no territory is skipped when Labor has worker room in its switched-on buildings of that family (0x418e08) and its workers are fewer than half that room (rounded toward zero), unless the colony is marked short of food and the entry is a farm.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x418e72-0x418e7a
# argument 1: player number 0 to 6; argument 2: the Labor minister's slot in the player record
i32 labor = sx16(i16[argument 2 + 0x42])     # the minister's labor: workers given ; 0x418e7b-0x418e82
i32 entry = 0                                                ; 0x418e85
ptr territory = u32[0x4b587e + entry * 6]     # Labor's wanted-building list, territory of the entry (0 for anywhere) ; 0x418e87-0x418e91
i32 type = sx8(i8[0x4b587c + entry * 6])     # Labor's wanted-building list, building type of the entry ; 0x418e94-0x418e97
while entry < i32[0x4b58c4] (signed)     # count of Labor's wanted-building list; tested before each pass (jumps to the test first) ; 0x418e9f, 0x418f2e-0x418f34
{
    if sx8(i8[0x4979ab + type * 40]) == 1     # building table byte 7 family: 1, farms ; 0x418ea4-0x418eb0
    {
        i32 purpose = 12     # food ; 0x418eb2-0x418eb7
    }
    else
    {
        purpose = 0     # no resource purpose ; 0x418eb9
    }
    i32 room = LaborMinisterWorkerRoomOfFamily 0x418e08(sx8(i8[0x4979ab + type * 40]), argument 2, 0x4b4d60)     # worker room of the minister's switched-on buildings of that family; 0x4b4d60 the colony's territory list ring, first entry ; 0x418ebb-0x418ecf
    u16[argument 2 + 0x44] = trunc16(type)     # the slot's wanted building type, read by 0x41372f ; 0x418ed4-0x418ed7
    if territory == 0 and room != 0 and room / 2 > labor (signed)     # a building for anywhere, the minister has working buildings of its family and fewer workers than half their room; sar with the sign fix-up: rounds toward zero ; 0x418edb-0x418eef
    {
        if i32[0x4b58c8 + argument 1 * 4] == 0, go to next     # the colony is not marked short of food ; 0x418ef1-0x418efc
        if purpose != 12, go to next     # not a farm ; 0x418efe-0x418f01
    }
    ComputerPlayerMinisterBuildingPlace 0x41372f(u32[0x4b5870], argument 2, territory, purpose)     # 0x4b5870 the Labor minister's current player record (set by 0x419696); result not used ; 0x418f03-0x418f10
    next: entry = entry + 1                                  ; 0x418f15
    territory = u32[0x4b587e + entry * 6]     # read one entry past the count on the last pass ; 0x418f16-0x418f20
    type = sx8(i8[0x4b587c + entry * 6])                     ; 0x418f23-0x418f26
}
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8 ; 0x418f3a-0x418f40
```
