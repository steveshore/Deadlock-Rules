# 0x4181ad CommerceMinisterBuildingListChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4181ad |
| Name | CommerceMinisterBuildingListChoose |
| Range | 0x4181ad-0x4183cc 543 sha256:9ffd1359e30845fd5866252f612ec2a7869be0f95857d8ec3bee738fefe75b5c |
| System | 12 |
| File | 12_computer_players/0x4181ad_CommerceMinisterBuildingListChoose.md |
| Status | written |
| Build order | 3 |
| Tracker | 579 |
| Rules | F33.12 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); list:ptr@[ebp+0xc] (the colony's territory list ring, first entry; only passed on to CommerceMinisterForecastFill) |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number, the player record passed to 0x418055); 0x4ed566:player record + 0x5a minister slots, 0x56 bytes each (the address is used as a number); 0x4ed567:i8 player record + 0x5a + 0x56 x minister + 0x1, the minister's weight; slot + 0x26 + 2 x resource (i16 request of resource 0 to 11); slot + 0xe + 2 x resource (i16 grant of resource 0 to 11); 0x4ed668:player record + 0x15c, the Commerce slot (slot 3; the address is used as a number); 0x4b5758:i16 demand by resource (12 values, to 0x4b5770); 0x4b575c:i16 demand entry 2 energy; 0x4b576e:i16 demand entry 11 energy upkeep; 0x4b5774:i32 priority by resource (12 entries, to 0x4b57a4; the address is used as a number); 0x4b57a4:i32 resources in priority order (12 entries); 0x4b5804:i32 Commerce forecast by resource (12 entries); 0x4b5864:u32 Commerce list count; 0x4b586c:ptr current minister slot (the address is used as a number); 0x4769a0:i32 Commerce building by resource (12 entries); [ebp - 0xac] (35 i32 listed flags by building type); [ebp - 0x20] (6 i32 weights by minister) |
| Writes | 0x4b5758:i16 demand by resource, 12 values (cleared each pass, then the six ministers' requests added, 16-bit, wraps); 0x4b575c:i16 demand entry 2 energy (the larger of energy and upkeep when energy's priority is not below upkeep's); 0x4b576e:i16 demand entry 11 energy upkeep (the larger of the two when upkeep's priority is higher); 0x4b5774:i32 priority by resource, 12 entries (cleared each pass; the highest weight; negated while ordering); 0x4b57a4:i32 resources in priority order, 12 entries; 0x4b5834:i32 Commerce building list, 12 entries (emptied, then building types appended); 0x4b5864:u32 Commerce list count (0, then 1 added per type); 0x4b586c:ptr current minister slot (each slot in turn, last the Commerce slot); [ebp - 0xac] listed flags |
| Random | none |
| Calls | 0x45f34c; 0x418055 CommerceMinisterForecastFill; 0x4125bb ComputerPlayerMinisterRequestBuildingCostAdd |
| Called by | 0x4186cc CommerceMinisterScore |
| Data | computer_players.json#tables.commerce_building_by_resource |
| Tests |  |

## What it does

The Commerce minister's choice (spec F33.12): fills the forecast (0x418055), then repeats until a pass adds nothing: sums the six ministers' requests into the demand 0x4b5758 and takes each resource's priority as the highest weight of a minister whose request is above its grant (for energy upkeep also any request above 0), merges energy and energy upkeep, orders the resources by priority into 0x4b57a4, and for each place where the forecast is below the demand appends that resource's building (table 0x4769a0; each type once, none for 0) to the list 0x4b5834 and adds its cost to the Commerce request (0x4125bb). The ordering repeats one resource in the places after the resources with a priority above 0 (spec .306613), so other resources of priority 0 are never checked.

## How it is used

The list 0x4b5834 with its count 0x4b5864 is what the Commerce orders place (0x4183cc, 0x4183d7-0x41843f), and its first entry is the wish 0x4186cc keeps at slot + 0x44; the bar step 0x41844c reads the demand 0x4b5758 (0x4185b3).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xac; push ebx; push esi; push edi ; 0x4181ad-0x4181b8
ptr priority = 0x4b5774     # 12 i32 priorities by resource (0 to 11, 11 energy upkeep) ; 0x4181b9
ptr current_slot = 0x4b586c     # the current minister slot pointer ; 0x4181be
# listed = [ebp - 0xac]: 35 i32 flags by building type (0 to 34), 1 once the type is on the list
call 0x45f34c(address of listed, 0, 0x8c)     # memset: no type listed ; 0x4181c3-0x4181d6
call 0x45f34c(0x4b5834, 0, 0x30)     # memset: the Commerce building list, 12 i32 entries, emptied ; 0x4181d9-0x4181e7
CommerceMinisterForecastFill 0x418055(0x4ed50c + argument 1 * 0x25e, argument 2)     # player record, the colony's territory list ; 0x4181ea-0x4181fb
u32[0x4b5864] list_count = 0 ; 0x418200-0x418202
while added != 0     # tested at the end of each pass; the first pass always runs ; 0x4183b9-0x4183bd
{
    call 0x45f34c(0x4b5758, 0, 0x18)     # memset: the 12 i16 demand values to 0 ; 0x418207-0x418215
    call 0x45f34c(priority, 0, 0x30)     # memset: the 12 priorities to 0 ; 0x418218-0x418222
    i32 added = 0     # local_0x4 ; 0x418225-0x418227
    i32 minister = 0 ; 0x41822a
    while minister < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41829f-0x4182a3
    {
        u32[current_slot] = 0x4ed566 + argument 1 * 0x25e + minister * 0x56     # player record + 0x5a + 0x56 x minister ; 0x41822c-0x41823e
        i32 weight[minister] = sx8(i8[0x4ed567 + argument 1 * 0x25e + minister * 0x56])     # slot + 1 weight; weight = [ebp - 0x20], 6 i32 ; 0x418240-0x418255
        i32 resource = 0 ; 0x418259
        while resource < 12 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418299-0x41829d
        {
            u16[0x4b5758 + resource * 2] = trunc16(i16[0x4b5758 + resource * 2] + i16[u32[current_slot] + 0x26 + resource * 2])     # demand += the minister's request; 16-bit, wraps ; 0x41825b-0x418262
            i16 request = i16[u32[current_slot] + 0x26 + resource * 2] ; 0x41826a-0x41826c
            if request > i16[u32[current_slot] + 0xe + resource * 2] (signed)     # above the grant ; 0x418271-0x418278
                or (resource == 11 and i16[u32[current_slot] + 0x26 + resource * 2] > 0 (signed))     # upkeep: any request above 0 ; 0x41827a-0x418287
            {
                if i32[priority + resource * 4] < weight[minister] (signed), i32[priority + resource * 4] = weight[minister]     # the highest weight ; 0x418289-0x418296
            }
            resource = resource + 1 ; 0x418299
        }
        minister = minister + 1 ; 0x41829f
    }
    # energy (2) and energy upkeep (11) are merged: the larger demand goes to the one with the higher priority (energy on a tie), the other's priority becomes 0
    if i32[priority + 0x2c] > i32[priority + 0x8] (signed) ; 0x4182a5-0x4182ab
    {
        i32[priority + 0x8] = 0 ; 0x4182ad-0x4182af
        u16[0x4b576e] demand_upkeep = (i16[0x4b575c] demand_energy > i16[0x4b576e] (signed)) ? i16[0x4b575c] : i16[0x4b576e] ; 0x4182b2-0x4182d6
    }
    else
    {
        i32[priority + 0x2c] = 0 ; 0x4182d8-0x4182da
        u16[0x4b575c] demand_energy = (i16[0x4b575c] > i16[0x4b576e] (signed)) ? i16[0x4b575c] : i16[0x4b576e] ; 0x4182dd-0x4182fb
    }
    # order the resources by priority: each pass takes the first highest, starting from resource 0's current value, and negates it
    i32 place = 0 ; 0x418301
    while place < 12 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41832d-0x418331
    {
        i32 best_resource = 0     # local_0x8 ; 0x418303-0x418305
        i32 best = i32[priority + 0] ; 0x418308
        i32 resource = 0 ; 0x41830a
        while resource < 12 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418317-0x41831b
        {
            if best < i32[priority + resource * 4] (signed)     # strictly greater only ; 0x41830c-0x41830f
            {
                best = i32[priority + resource * 4] ; 0x418311
                best_resource = resource ; 0x418314
            }
            resource = resource + 1 ; 0x418317
        }
        i32[0x4b57a4 + place * 4] order = best_resource     # 12 i32 resources in priority order ; 0x41831d-0x418320
        i32[priority + best_resource * 4] = -i32[priority + best_resource * 4]     # a 0 stays 0, so it can be taken again ; 0x418327-0x41832a
        place = place + 1 ; 0x41832d
    }
    u32[current_slot] = 0x4ed668 + argument 1 * 0x25e     # player record + 0x15c: the Commerce slot (slot 3) ; 0x418333-0x418340
    place = 0 ; 0x418342
    while place < 12 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4183b3-0x4183b7
    {
        i32 resource = i32[0x4b57a4 + place * 4] ; 0x418344
        if i32[0x4b5804 + resource * 4] forecast < sx16(i16[0x4b5758 + resource * 2]) demand (signed) ; 0x41834b-0x41835c
        {
            i32 type = i32[0x4769a0 + resource * 4]     # building for the resource, 0 none ; 0x41835e
            if type != 0 and i32[listed + type * 4] == 0 ; 0x418365-0x418371
            {
                i32[0x4b5834 + u32[0x4b5864] * 4] = type     # onto the Commerce list ; 0x418373-0x418379
                u32[0x4b5864] = u32[0x4b5864] + 1 ; 0x418380
                i32[listed + type * 4] = 1 ; 0x418386
                ComputerPlayerMinisterRequestBuildingCostAdd 0x4125bb(argument 1, u32[current_slot], type)     # its cost into the Commerce request ; 0x418391-0x418397
                added = 1 ; 0x41839c
            }
            if i32[priority + place * 4] < 0 (signed), i32[priority + place * 4] = -i32[priority + place * 4]     # indexed by place, not resource; cleared again before any read ; 0x4183a3-0x4183ac
        }
        else
        {
            i32[priority + place * 4] = 0     # indexed by place; never read ; 0x4183ae-0x4183b0
        }
        place = place + 1 ; 0x4183b3
    }
}
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x4183c3-0x4183c9
```
