# 0x4183cc CommerceMinisterListedBuildingsPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4183cc |
| Name | CommerceMinisterListedBuildingsPlace |
| Range | 0x4183cc-0x41844c 128 sha256:0b9a6c2c8787d50b7ea898f1092afe2e88fa31dfdd63d1cd9d560d3204a81a29 |
| System | 12 |
| File | 12_computer_players/0x4183cc_CommerceMinisterListedBuildingsPlace.md |
| Status | written |
| Build order | 25 |
| Tracker | 580 |
| Rules | F33.12 |
| Arguments | cdecl; none (the player record and minister slot come from 0x4b5868 and 0x4b586c, set by the caller 0x41875c) |
| Returns | none |
| Reads | 0x4b5864:u32 Commerce list count; 0x4b5834:i32 Commerce building list, 12 entries (building types; the entry one past the last is also read, not used); 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4); 0x4769d0:u32 Commerce purpose by building family (15 32-bit values: 0, 13, 3, 15, 11, 5, 7, 11, 11, 11, 11, 5, 0, 0, 0); 0x4b5868:ptr current player record; player record + 0 (u8 player number); 0x498e3c:i16 Endurium Mining known-by bits (technology 15); 0x4b586c:ptr current minister slot |
| Writes | slot + 0x44 (u16 wanted building type, set to each listed type in turn; the last one stays) |
| Random | none |
| Calls | 0x41372f ComputerPlayerMinisterBuildingPlace |
| Called by | 0x41875c CommerceMinisterOrders |
| Data | computer_players.json#tables.commerce_purpose_by_family; buildings.csv; technologies.csv |
| Tests |  |

## What it does

Places every building on the Commerce list (spec F33.12 .307060, F33.8): for each listed type in order it sets the current minister slot's wanted building type (+0x44) and calls ComputerPlayerMinisterBuildingPlace 0x41372f for any territory with the purpose of the type's family (0x4769d0: farms 13 wood, mines 3 iron, power plants and Art Complex 15 energy, factories 11), a mine's purpose becoming 4 endurium when the player knows Endurium Mining. The results are not used.

## How it is used

Called once per turn by the Commerce orders 0x41875c, after it sets 0x4b5868 and 0x4b586c and names the research wish; the list is the one CommerceMinisterBuildingListChoose 0x4181ad filled in the score step.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x4183cc-0x4183d1
ptr player_record_pointer = 0x4b5868     # the address of u32[0x4b5868] current_player_record, read through below ; 0x4183d2
if u32[0x4b5864] commerce_list_count != 0 ; 0x4183d7-0x4183de
{
    i32 index = 0 ; 0x4183e0
    i32 type = i32[0x4b5834 + index * 4]     # Commerce building list, 12 entries ; 0x4183e2
    while index < i32[0x4b5864] (signed)     # tested before each pass ; 0x4183e9, 0x41843f-0x418445
    {
        i32 family = sx8(i8[0x4979ab + type * 40])     # building table byte 7 family ; 0x4183eb-0x4183ee
        u32 purpose = u32[0x4769d0 + family * 4]     # Commerce purpose by building family: 13 wood, 3 iron, 15 energy, 11 ; 0x4183f6
        if purpose == 3 and (1 << u8[u32[player_record_pointer] + 0]) & sx16(i16[0x498e3c]) != 0, purpose = 4     # a mine is wanted for endurium once the player (its number, player record + 0) knows Endurium Mining ; 0x4183fd-0x418418
        u16[u32[0x4b586c] + 0x44] = trunc16(type)     # current minister slot: wanted building type ; 0x41841d-0x418423
        ComputerPlayerMinisterBuildingPlace 0x41372f(u32[player_record_pointer], u32[0x4b586c], 0, purpose)     # any territory; the result is not used ; 0x418427-0x418432
        index = index + 1 ; 0x418437
        type = i32[0x4b5834 + index * 4]     # read before the count test: after the last entry the one past it is read and not used ; 0x418438
    }
}
frame pop edi; pop esi; pop ebx; pop ebp; ret ; 0x418447-0x41844b
```
