# 0x423152 RefuelCoverageOfOnePointMark
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423152 |
| Name | RefuelCoverageOfOnePointMark |
| Range | 0x423152-0x423210 190 sha256:67f02d941d93856e5e32b6dcdab89f687daff417fa3b07c359ec435b16431883 |
| System | 8 |
| File | 08_units_movement/0x423152_RefuelCoverageOfOnePointMark.md |
| Status | written |
| Build order | 4 |
| Tracker | 782 |
| Rules | Formulas 26 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record of the refuel point); player:i32@[ebp+0xc] (player number 0 to 6, the refuel point's owner) |
| Returns | none |
| Reads | 0x498e8c:i16 Neutrionic Fuel known-by bits (technology 17); 0x47fb68:i16 territory count; 0x4f2aec:ptr territory record 1 (the address is used as a number); 0x4f241e:ptr territory records, 0x6ce bytes each (the address is used as a number); territory + 0x662 + 2 x player (i16 route cost of the player), + 0x6d + player (i8 refuel mark) |
| Writes | territory + 0x6d + player:i8 refuel mark (9, 10 or 11, only where smaller than the old mark), in territory records 1 through the territory count |
| Random | none |
| Calls | 0x422f48 ReachableTerritoriesSearch |
| Called by | 0x423210 RefuelCoverageOfAllPlayersRefresh |
| Data | technologies.csv |
| Tests |  |

## What it does

Marks the refuel reach of one refuel point for a player (Formulas 26): the reach is 5 territory steps with Neutrionic Fuel, else 4; the reachable search 0x422f48 runs from the point's territory in path mode 3 (air, 1 per step) with flag 0x1000 << player; then every territory record 1 through the territory count whose route cost is within the reach gets mark 11 at the full reach, 10 one step inside and 9 nearer, unless its mark (+0x6d + player) is already smaller.

## How it is used

Called by 0x423210 for each finished Airport, Military Airbase or Fuel Depot of an owned territory and for each Shockwave Carrier. An aircraft of type t may end its turn where the mark is at most t (Turbo Wing Fighter 9, Starflare Bomber 10, Supernova Spyjet 11; spec .200254), which gives the reach - 2, reach - 1 and full reach of Formulas 26. It leaves the player's route costs and flag bits 0x1000 << player as the search set them.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x423152-0x42315a
i32 player = argument 2     # player number 0 to 6                ; 0x42315b
ptr new_mark_pointer = address of local_0x4     # the mark for the distance, kept at [ebp-4] ; 0x42315e
i32 reach = 5                                                     ; 0x423161
if (1 << player) & sx16(i16[0x498e8c]) == 0, reach = 4     # Neutrionic Fuel (technology 17) not known ; 0x423166-0x42317a
u32 flag = 0x1000 << player     # shift count from the low 5 bits ; 0x42317b-0x423182
call 0x422f48(argument 1, reach, 3, player, flag)     # ReachableTerritoriesSearch from the refuel point's territory, path mode 3 air (1 per step) ; 0x423184-0x42318c
ptr territory = 0x4f2aec     # territory record 1 (0x6ce-byte records from 0x4f241e) ; 0x423191-0x423196
while territory <= sx16(i16[0x47fb68]) * 0x6ce + 0x4f241e (unsigned)     # records 1 through the territory count; product signed, lower 32 bits kept; tested before the first pass ; 0x4231f0-0x423205
    i32 cost = sx16(i16[territory + 0x662 + player * 2])     # the player's route cost, 1000 when not reached ; 0x423198
    if reach >= cost (signed)                                     ; 0x4231a0-0x4231a2
        cost = sx16(i16[territory + 0x662 + player * 2])     # read again ; 0x4231a4
        i32 margin = reach - cost - 1     # 0 or more before the 1 is taken ; 0x4231ac-0x4231b0
        if reach - cost == 0     # borrow of the sub 1 (unsigned below 1): at the full reach ; 0x4231b3
            u32[new_mark_pointer] = 11                                ; 0x4231b9-0x4231bf
        else if margin == 0     # one step inside the reach ; 0x4231b5
            u32[new_mark_pointer] = 10                                ; 0x4231c1-0x4231c7
        else
            u32[new_mark_pointer] = 9     # 2 or more steps inside the reach (jmp at 0x4231b7) ; 0x4231b7, 0x4231c9
        end
        i32 old_mark = sx8(i8[territory + 0x6d + player])     # the player's refuel mark, kept at [ebp-8] ; 0x4231cf-0x4231d4
        ptr smaller_pointer = address of local_0x8 if old_mark < i32[new_mark_pointer] (signed), else new_mark_pointer     # jge 0x4231e3 picks the new mark ; 0x4231d7-0x4231e3
        u8[territory + 0x6d + player] = u8[smaller_pointer]     # the smaller of the old mark and the new mark is kept ; 0x4231e5-0x4231e7
    end
    territory = territory + 0x6ce                                 ; 0x4231eb
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 8 ; 0x423207-0x42320d
```
