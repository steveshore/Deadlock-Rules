# 0x4503bf ComputerTaskForceAttackTransferPartnerChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4503bf |
| Name | ComputerTaskForceAttackTransferPartnerChoose |
| Range | 0x4503bf-0x45054e 399 sha256:01b905a008cf720aef8a706596b2b4ea0f6b23e0781772ca3431286d6d82c136 |
| System | 12 |
| File | 12_computer_players/0x4503bf_ComputerTaskForceAttackTransferPartnerChoose.md |
| Status | written |
| Build order | 4 |
| Tracker | 1783 |
| Rules | F33.15 |
| Arguments | stdcall ret 0x14; player:i32@[ebp+8] (computer player number 0 to 6); enemy:i32@[ebp+0xc] (the task force's enemy player number); continent:i32@[ebp+0x10] (continent + 0x22 of the first member's territory); list:ptr@[ebp+0x14] (first entry of the colony's territory list ring, 0x4b4d60: entry + 0 territory, + 4 next entry; also used as the cursor); territory_out:ptr@[ebp+0x18] (receives the chosen territory record) |
| Returns | i32@eax the chosen partner's player number; -1 when none, or when no start territory was found on continent 0 (then territory_out is not written); on any other continent with no start territory the search runs from the continent number as if it were a territory record (spec .323992) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e: territory records of 0x6ce bytes, record 0 to the count (+ 0x20 i8 owner, + 0x22 i8 continent, + 0x7e u8 in use, + 0x5c0 seven i16 neighbor bit values, + 0x662 + 2 x player i16 route cost); 0x4f2aec: territory record 1, the scan start; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 3 or more a computer); 0x4b5330:u32 enemy masks, one per player; list entry + 0 (ptr territory), + 4 (ptr next entry) |
| Writes | u32[territory_out] (ptr chosen territory, 0 when none); by ReachableTerritoriesSearch 0x422f48: flag bit 0x1000 << player and the player's route cost in every territory |
| Random | none |
| Calls | 0x422f48 ReachableTerritoriesSearch |
| Called by | 0x4506ff ComputerTaskForceAttackTargetChoose |
| Data | none |
| Tests |  |

## What it does

Picks a computer player to take the task force's members over (Transfer): from the enemy's first territory on the continent (records 1 to the territory count) it runs the ground route search (0x422f48, mode 1, range 1000), then over the in-use neighbors of every territory of the colony's list it keeps the one with the lowest route cost below 1000 (the first of equals) whose owner is another computer player (type 3 or more) at war with the enemy and not in this player's enemy mask. It writes that territory (0 when none) and returns its owner, or -1.

## How it is used

Called only by the Attack and Ghosts target 0x4506ff (0x4509c2), with the colony list 0x4b4d60, when no target is reachable and the enemy is within 2 City Centers of the target or flag 0x40 is set; on a player found the caller gives the members mission 13 + that player's race (Transfer) and the territory as destination.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x4503bf-0x4503c7
i32 continent = argument 3     # the first member's continent    ; 0x4503c8
i32 player = argument 1     # the computer player whose task force this is ; 0x4503cb
ptr list_head = argument 4     # first entry of the colony's territory list ring (0x4b4d60 at the only call site: entry + 0 territory, + 4 next entry) ; 0x4503ce-0x4503d1
i32 best_cost = 1000                                             ; 0x4503d4
ptr best_territory = 0                                           ; 0x4503db-0x4503dd
i32 best_owner = -1                                              ; 0x4503e0
i32 start = argument 3     # start is eax on entry: the only caller (0x4509c2) leaves the continent number there, the same as argument 3; it stays when no territory matches ; 0x4503bf
ptr territory = 0x4f2aec     # territory record 1 (records of 0x6ce bytes from 0x4f241e) ; 0x4503e7
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # tested first; territory count; records 1 to the count, both included ; 0x4503ee, 0x450413-0x450429
    if sx8(i8[territory + 0x20]) == argument 2     # owner is the enemy ; 0x4503f0-0x4503fa
        if continent == sx8(i8[territory + 0x22])     # on the continent ; 0x4503fc-0x450405
            start = territory                                    ; 0x450407
            go to found     # leaves the loop                    ; 0x45040a
        end
    end
    territory = territory + 0x6ce                                ; 0x45040c
end
found: if start == 0, return -1                                  ; 0x45042b-0x450432
ReachableTerritoriesSearch 0x422f48(start, 1000, 1, player, 0x1000 << player)     # mode 1 ground; sets the player's route cost (+ 0x662 + 2 x player) in each territory reached ; 0x450437-0x45044a
ptr entry = argument 4     # argument 4 itself, from the list head on ; 0x45044f
while entry != list_head     # tested at the end of each pass; the first pass always runs ; 0x45044f
    ptr colony_territory = u32[entry]     # entry + 0 territory  ; 0x450452-0x450454
    i32 word_index = 0                                           ; 0x450457-0x450459
    while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45045c
        i16 neighbor_bits = i16[colony_territory + word_index * 2 + 0x5c0]     # neighbor territory bits, 16 per 16-bit value ; 0x45045f-0x450462
        i32 bit = 0                                              ; 0x45046a
        while neighbor_bits != 0 and bit < 16 (signed)     # tested first ; 0x45046c, 0x45050a-0x450512
            if (neighbor_bits & 1) != 0                         ; 0x450471-0x450474
                ptr neighbor = 0x4f241e + (word_index * 16 + bit) * 0x6ce     # signed, lower 32 bits kept ; 0x45047a-0x450488
                if u8[neighbor + 0x7e] != 0     # in use        ; 0x45048e-0x450492
                    i32 owner = sx8(i8[neighbor + 0x20])     # read again at each use ; 0x450494
                    if player != owner and owner + 1 != 0     # another player's; -1 is no owner ; 0x450498-0x4504a1
                        if sx8(i8[0x4ed50d + owner * 0x25e]) >= 3 (signed)     # player record + 1 type: a computer player ; 0x4504a3-0x4504b8
                            if ((1 << argument 2) & u32[0x4b5330 + owner * 4]) != 0     # the owner is at war with the enemy ; 0x4504ba-0x4504cf
                                if ((1 << trunc8(owner)) & u32[0x4b5330 + player * 4]) == 0     # this player is not at war with the owner ; 0x4504d1-0x4504e2
                                    if sx16(i16[neighbor + player * 2 + 0x662]) < best_cost (signed)     # route cost from the start; ties keep the first ; 0x4504e4-0x4504ef
                                        best_territory = neighbor ; 0x4504f1
                                        best_cost = sx16(i16[neighbor + player * 2 + 0x662]) ; 0x4504f4-0x4504fc
                                        best_owner = owner       ; 0x4504ff-0x450503
                                    end
                                end
                            end
                        end
                    end
                end
            end
            bit = bit + 1                                        ; 0x450506
            neighbor_bits = neighbor_bits >> 1 (signed, 16-bit; a set top bit stays set, so the count of 16 ends the loop) ; 0x450507
        end
        word_index = word_index + 1                              ; 0x450518
    end     # loop test: word_index < 7 (signed)                 ; 0x45051b-0x45051f
    entry = u32[entry + 4]     # next entry of the ring, kept in argument 4 ; 0x450525-0x45052b
end     # loop test: entry != list_head                          ; 0x45052e-0x450534
u32[argument 5] = best_territory     # 0 when none               ; 0x45053a-0x450540
return best_owner     # -1 when none                             ; 0x450542
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x450545-0x45054b
```
