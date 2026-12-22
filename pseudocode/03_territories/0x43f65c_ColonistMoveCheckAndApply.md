# 0x43f65c ColonistMoveCheckAndApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f65c |
| Name | ColonistMoveCheckAndApply |
| Range | 0x43f65c-0x43f788 300 sha256:61e8b91ccd868aefe8ea3f656156abd76eb4c1e61bf1a35f56f72cceeb5dfcfc |
| System | 3 |
| File | 03_territories/0x43f65c_ColonistMoveCheckAndApply.md |
| Status | written |
| Build order | 7 |
| Tracker | 1349 |
| Rules | W5 |
| Arguments | stdcall ret 0x10; source:ptr@[ebp+8] (territory record colonists leave); destination:ptr@[ebp+0xc] (territory record colonists go to); count:i32@[ebp+0x10] (colonists moved); player_move:u32@[ebp+0x14] (1 a move a player made on the map: 0x4281d3 assignment; 0 a computer player's move: 0x42836a) |
| Returns | i32@eax 1 when the move was made, 0 when it was refused |
| Reads | 0x4ed518:i32 player records + 0xc treasury (0x25e-byte records from 0x4ed50c; index the source owner); source+0x20:i8 owner; destination+0x20:i8 owner; source+0x30:i16 population; destination+0x30:i16 population; source+0x27:i8 morale; destination+0x27:i8 morale; source+0x1c:u8 flags, bit 0x20 plague |
| Writes | 0x4ed518:i32 player records + 0xc treasury (the owner pays (count + 3) / 4); destination+0x27:u8 morale; source+0x30:u16 population; destination+0x30:u16 population |
| Random | none |
| Calls | 0x43f788 HousingRoomOfTerritory; 0x428d62 BuildingOfFamilyFind; 0x437021 EventMessagePost; 0x447e60 EventRecordCreateInTerritory; 0x4281d3 TerritoryWorkersAssignAutomatically; 0x42836a TerritoryWorkersRestaffAfterComputerMove |
| Called by | 0x445d69 ReceiveMoveColonistsBetweenTerritories; 0x445dd5 SendMoveColonistsBetweenTerritories |
| Data | none |
| Tests |  |

## What it does

Moves colonists between two territories of the same owner when the move is allowed (W5): the source has an owner, the two differ, the owner's treasury holds (count + 3) / 4 credits (signed shift, so 1 credit per 4 colonists rounded up), count is at most the source population, the destination's housing room (0x43f788) holds its population plus count, and the destination has a Housing (family 13, finished or not). Then it charges that price, sets the destination's morale to (destination population x destination morale + count x source morale) / (count + destination population) (signed, rounds toward zero, low byte kept), spreads a plague from the source (message 73 by 0x437021, a plague event of length 2 by 0x447e60), moves the population and re-staffs both territories, source first.

## How it is used

Called by the network command handlers of the colonist move, 0x445d69 (received) and 0x445dd5 (sent); the last argument comes from the command and chooses the re-staffing routine.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x43f65c-0x43f664
i32 count = argument 3     # colonists to move                   ; 0x43f665
ptr destination = argument 2     # territory record              ; 0x43f668
ptr source = argument 1     # territory record                   ; 0x43f66b
if sx8(i8[source + 0x20]) + 1 == 0, go to refused     # source owner -1: no owner ; 0x43f66e-0x43f673
if destination == source, go to refused                          ; 0x43f679-0x43f67b
if u8[source + 0x20] != u8[destination + 0x20], go to refused     # owners differ ; 0x43f681-0x43f687
i32 treasury = i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e]     # player records + 0xc treasury of the owner; index product signed, lower 32 bits kept ; 0x43f68d-0x43f697
i32 price = count + 3                                            ; 0x43f69e
if price < 0 (signed), price = price + 3                         ; 0x43f6a1-0x43f6a5
price = price >> 2     # signed shift; with the 3 added for a negative value it rounds toward zero: (count + 3) / 4 ; 0x43f6a8
if treasury < price (signed), go to refused                      ; 0x43f6ab-0x43f6ad
if count > sx16(i16[source + 0x30]) (signed), go to refused     # more than the source population ; 0x43f6b3-0x43f6b9
i32 room = HousingRoomOfTerritory 0x43f788(destination)          ; 0x43f6bf-0x43f6c0
if room < sx16(i16[destination + 0x30]) + count (signed), go to refused     # no room at the destination ; 0x43f6c5-0x43f6cd
if BuildingOfFamilyFind 0x428d62(destination, 13, 0) + 1 == 0, go to refused     # no Housing (family 13), finished or not ; 0x43f6d3-0x43f6de
price = count + 3                                                ; 0x43f6e4
if price < 0 (signed), price = price + 3                         ; 0x43f6e7-0x43f6eb
price = price >> 2     # signed shift, as above: (count + 3) / 4 ; 0x43f6ee
i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e] = i32[0x4ed518 + sx8(i8[source + 0x20]) * 0x25e] - price     # treasury of the owner; index product signed, lower 32 bits kept ; 0x43f6f1-0x43f6fb
i32 destination_population = sx16(i16[destination + 0x30])       ; 0x43f702
i32 destination_morale = sx8(i8[destination + 0x27])             ; 0x43f706-0x43f70a
i32 source_morale = sx8(i8[source + 0x27])                       ; 0x43f70d-0x43f711
i32 weighted = lower32(destination_population * destination_morale)     # signed 64-bit product, lower 32 bits kept ; 0x43f714-0x43f716
weighted = weighted + count * source_morale     # signed, lower 32 bits kept ; 0x43f719-0x43f71f
i32 total = count + destination_population                       ; 0x43f721-0x43f724
u8[destination + 0x27] = trunc8(weighted / total)     # morale; signed, rounds toward zero; a total of 0 is a divide fault ; 0x43f726-0x43f729
if (u8[source + 0x1c] & 0x20) != 0     # source has the plague   ; 0x43f72c-0x43f730
{
    EventMessagePost 0x437021(sx8(i8[destination + 0x20]), 73, source, destination, 0, 0)     # post message 73 (plague spread) to the owner ; 0x43f732-0x43f738, 0x43f73a, 0x43f73e-0x43f73f
    call 0x447e60(1, destination, 2)     # start an event of type 1 (plague) of length 2 in the destination; stdcall ret 0xc ; 0x43f744-0x43f749
}
u16[source + 0x30] = trunc16(u16[source + 0x30] - trunc16(count))     # population ; 0x43f74e
u16[destination + 0x30] = trunc16(u16[destination + 0x30] + trunc16(count))     # population ; 0x43f752
if argument 4 != 0     # a player's own move                     ; 0x43f756-0x43f75a
{
    TerritoryWorkersAssignAutomatically 0x4281d3(source)      ; 0x43f75c-0x43f75d
    TerritoryWorkersAssignAutomatically 0x4281d3(destination) ; 0x43f762-0x43f763
}
else     # jumped over by 0x43f768                               ; 0x43f768
{
    TerritoryWorkersRestaffAfterComputerMove 0x42836a(source)    ; 0x43f76a-0x43f76b
    TerritoryWorkersRestaffAfterComputerMove 0x42836a(destination) ; 0x43f770-0x43f771
}
return 1     # jumps to the frame exit                           ; 0x43f776-0x43f77b
refused: return 0                                                ; 0x43f77d
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0x10 ; 0x43f77f-0x43f785
```
