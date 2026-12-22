# 0x4298d5 UnitQueueBuildUnits
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4298d5 |
| Name | UnitQueueBuildUnits |
| Range | 0x4298d5-0x429ad6 513 sha256:e5102a830a0c8b100be3bff86f2bd297a95fa80e516316643598b34f3e783abc |
| System | 6 |
| File | 06_buildings/0x4298d5_UnitQueueBuildUnits.md |
| Status | written |
| Build order | 13 |
| Tracker | 938 |
| Rules | B8; Formulas 31 |
| Arguments | stdcall ret 0xc; territory:ptr@[ebp+8] (territory record of the building); building:ptr@[ebp+0xc] (building record with a unit queue); output:i32@[ebp+0x10] (this turn's unit output of the building, in labor points) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4784a8:u32 16 bytes of 0 copied to start the finished-type list (4 x u32); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x498540:u32 unit table bytes 0-3 name pointer (24-byte records); 0x4979a4:u32 building table bytes 0-3 name pointer (40-byte records); 0x4f241e territory records of 0x6ce bytes (the address is used as a number: the launch ocean's record); 0x4ed50c player records of 0x25e bytes (the address is used as a number: the owner's record); building + 0x14 (u16 labor left), + 0x23 + place (i8 unit type), + 0x28 + 2 x place (i16 labor left of the place), + 0x10 (i16 launch ocean territory), + 0x2 (u8 flags, bit 0x8 circular queue), + 0x4 (i8 building type); territory + 0x20 (i8 owner) |
| Writes | building + 0x28 + 2 x place (u16 labor left, paid off one point at a time; 0 when the unit is finished), + 0x23 + place (u8 unit type, 0 when finished), + 0x5c + 0x2c x place (44-byte paid record, set to 0 by memset when finished); then UnitQueueCloseGaps 0x42984c and, for a circular queue, UnitQueueAddUnit 0x429696 write the queue |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x422656 UnitCreateInTerritory; 0x45f34c; 0x437021 EventMessagePost; 0x42984c UnitQueueCloseGaps; 0x429696 UnitQueueAddUnit |
| Called by | 0x42a312 TerritoryProductionBarsApply |
| Data | units.csv; buildings.csv |
| Tests |  |

## What it does

Spends a finished building's unit output on its queue (spec B8, Formulas 31 .85250): place by place, a unit whose materials are in (labor left not -1) has its labor left lowered by 1 per output point until it or the output reaches 0, and the leftover output carries on to the next place. A unit with labor left 0 is made in the territory (warships and Sea Transports in the launch ocean, building + 0x10) by 0x422656; when that works the place is emptied and the owner gets message 55, and when it fails the unit waits. Then the queue is closed up (0x42984c); with the circular-queue bit each unit finished this turn is queued again (0x429696: message 52 when queued again, also when only materials are short and the place waits with labor left -1; message 57 when refused and dropped, and for the local colony a refused payment also opens the "Not enough Stuff!" box, 0x4436ef); last, when a unit was finished and the first place's labor left is 0, message 56.

## How it is used

Called by the bar output step 0x42a312, when its second argument is not 0 and its third is 1, with the output of the building's unit bar.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x1c; push ebx; push esi; push edi ; 0x4298d5-0x4298dd
# territory = argument 1 (territory record of the building); it is read from the frame where used
i32 output = argument 3     # unit output this turn, in labor points ; 0x4298de
ptr building = argument 2     # building record              ; 0x4298e1
i32 any_finished = 0     # local_0x8                         ; 0x4298e4-0x4298e6
i32 finished[4] (local_0x1c) = the 16 bytes at 0x4784a8     # all 0: the type finished in each place this turn; rep movsd, with esi and edi saved around it ; 0x4298e9-0x4298fb
if u16[building + 0x14] != 0, return     # labor left not 0: still under construction; jumps to the frame exit ; 0x4298fc-0x429901
i32 place = 0     # queue place 0 to 3                       ; 0x429907
while place < 4 (signed)     # tested at the end of each pass; the first test would always pass ; 0x429a03-0x429a06
{
    i32 type = sx8(i8[building + 0x23 + place])     # local_0x4, unit type (0 = empty place) ; 0x429909-0x42990e
    if type != 0 and sx16(i16[building + 0x28 + place * 2]) >= 0 (signed)     # labor left -1: the materials are not all in, the unit waits ; 0x429911-0x42991f
    {
        while output != 0 and sx16(i16[building + 0x28 + place * 2]) > 0 (signed)     # tested first; leftover output carries on to the next place ; 0x429925, 0x42992d-0x429937
        {
            u16[building + 0x28 + place * 2] = trunc16(u16[building + 0x28 + place * 2] - 1)     # one labor point paid off ; 0x429927
            output = output - 1                              ; 0x42992c
        }
        if sx16(i16[building + 0x28 + place * 2]) <= 0 (signed)     # the unit's labor is paid off ; 0x429939-0x42993f
        {
            # ptr place_territory (local_0xc): the territory the unit appears in
            if sx8(i8[0x49854b + type * 24]) == 5 or sx8(i8[0x49854b + type * 24]) == 4     # unit table byte 11, class (read twice): warship or Sea Transport ; 0x429945-0x429969
            {
                if u16[building + 0x10] != 0     # launch ocean territory ; 0x42996b-0x429970
                {
                    place_territory = 0x4f241e + sx16(i16[building + 0x10]) * 0x6ce     # territory record of the launch ocean; low 32 bits ; 0x429972-0x429985
                }
                else
                {
                    DebugLogMessageWrite 0x430287(0x478512 "Building Ship in NULL territory.")     # DEBUG.TXT line; place_territory keeps whatever the stack held ; 0x429987-0x429991
                }
            }
            else
            {
                place_territory = argument 1                 ; 0x429993-0x429996
            }
            ptr unit = call 0x422656(place_territory, sx8(i8[argument 1 + 0x20]), type)     # make the unit for the territory's owner; 0 when it cannot be placed (unit limit, U1) ; 0x429999-0x4299a7
            if unit != 0     # placed; otherwise the unit waits in its place with labor left 0 ; 0x4299ac-0x4299ae
            {
                u8[building + 0x23 + place] = 0              ; 0x4299b0
                u16[building + 0x28 + place * 2] = 0         ; 0x4299b5
                call 0x45f34c(building + 0x5c + place * 0x2c, 0, 0x2c)     # memset: the place's 44-byte paid record to 0; cdecl ; 0x4299bc-0x4299ce
                EventMessagePost 0x437021(sx8(i8[argument 1 + 0x20]), 55, u32[0x498540 + type * 24], argument 1, 0, 0)     # post message 55 (unit finished) to the owner, unit table bytes 0-3 name ; 0x4299d1-0x4299ef
                any_finished = 1                             ; 0x4299f4
                finished[place] = type                       ; 0x4299fb-0x4299fe
            }
        }
    }
    place = place + 1                                        ; 0x429a02
}
UnitQueueCloseGaps 0x42984c(building)     # the units behind the emptied places move up ; 0x429a0c-0x429a0d
if (u8[building + 0x2] & 8) != 0     # flags 16-bit value bit 0x8: circular queue ; 0x429a12-0x429a16
{
    place = 0                                                ; 0x429a1c
    while place < 4 (signed)     # tested at the end of each pass; the first test would always pass ; 0x429a97-0x429a9a
    {
        if finished[place] != 0                              ; 0x429a1e-0x429a23
        {
            i32 result = UnitQueueAddUnit 0x429696(argument 1, 0x4ed50c + sx8(i8[argument 1 + 0x20]) * 0x25e, building, finished[place])     # queue it again: territory, the owner's player record (low 32 bits), building, type ; 0x429a25-0x429a41
            if (result & 0xf001) == 0     # queued again: credits paid, materials possibly still short (labor left -1)  ; 0x429a46-0x429a4b
            {
                EventMessagePost 0x437021(sx8(i8[argument 1 + 0x20]), 52, u32[0x498540 + finished[place] * 24], argument 1, 0, 0)     # post message 52 (queued again) ; 0x429a4d-0x429a71
            }
            else
            {
                EventMessagePost 0x437021(sx8(i8[argument 1 + 0x20]), 57, u32[0x498540 + finished[place] * 24], 0, 0, 0)     # post message 57 (could not be paid, dropped), no territory ; 0x429a73-0x429a91
            }
        }
        place = place + 1                                    ; 0x429a96
    }
}
if any_finished != 0 and u16[building + 0x28] == 0     # a unit was finished and the first place's labor left is 0 ; 0x429a9c-0x429aa7
{
    EventMessagePost 0x437021(sx8(i8[argument 1 + 0x20]), 56, u32[0x4979a4 + sx8(i8[building + 0x4]) * 40], argument 1, 0, 0)     # post message 56 with the building type's name (building table bytes 0-3) ; 0x429aa9-0x429ac8
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x429acd-0x429ad3
```
