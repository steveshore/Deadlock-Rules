# 0x45115a StolenResourcesDestinationTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45115a |
| Name | StolenResourcesDestinationTerritory |
| Range | 0x45115a-0x4511dc 130 sha256:0202e6ea4de299fe72b41ff6ae5df7d4d7f7dc5d61e9b8b625dee7878b784a29 |
| System | 10 |
| File | 10_missions_events/0x45115a_StolenResourcesDestinationTerritory.md |
| Status | written |
| Build order | 4 |
| Tracker | 1800 |
| Rules | F27.6 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (the thief's player number, unit + 0x8); target:ptr@[ebp+0xc] (territory record where the resources are stolen) |
| Returns | i32@eax the territory number of the thief's own territory with the lowest route cost from the target (air route search, budget 100), the lower-numbered one on a tie; -1 for none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number for the loop end); 0x4f2aec:territory record 1, the loop start (the address is used as a number); territory + 0x1c (u32 flags, bit 0x1000 << player: reached by the search), + 0x20 (i8 owner), + 0x662 + 2 x player (i16 route cost of the player), + 0x1a (i16 territory number) |
| Writes | none (ReachableTerritoriesSearch 0x422f48 writes the flags and route costs) |
| Random | none |
| Calls | 0x422f48 ReachableTerritoriesSearch |
| Called by | 0x451365 MissionPassResultsApply |
| Data | none |
| Tests | T3-0x45115a-01 |

## What it does

Finds where Steal Resources sends its goods (spec F27.6): runs the route search 0x422f48 from the target with budget 100, path mode 3 (air) and the reached bit 0x1000 << player, then walks territories 1 to the count and returns the number of the thief's own reached territory with the lowest route cost (below 1000, strictly lower replaces, so a tie keeps the lower number), or -1 when there is none.

## How it is used

Called by the mission step 0x451365 for Steal Resources (0x451b18) after the caught check; -1 ends the mission's turn with nothing taken.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x45115a-0x45115f
i32 player = argument 1     # the thief's colony ; 0x451160
i32 nearest_number = -1     # territory number found, -1 for none ; 0x451163
i32 lowest_cost = 1000                                           ; 0x451166
u32 reached_bit = 0x1000 << player     # shift count: the low 5 bits of the player number ; 0x45116b-0x451172
ReachableTerritoriesSearch 0x422f48(argument 2, 100, 3, player, reached_bit)     # from the target territory record, budget 100, path mode 3 (air) ; 0x451174-0x45117d
ptr territory = 0x4f2aec     # territory record 1 (territory records from 0x4f241e, 0x6ce bytes each) ; 0x451182
go to test     # the loop is tested at its foot                  ; 0x451187
loop: u32 bit = 0x1000 << player                                 ; 0x451189-0x451190
if (bit & u32[territory + 0x1c]) != 0     # reached by the search ; 0x451192-0x451195
    if player == sx8(i8[territory + 0x20])     # the thief's own territory ; 0x451197-0x45119d
        if lowest_cost > sx16(i16[territory + 0x662 + player * 2]) (signed)     # route cost of the player; a tie keeps the earlier territory ; 0x45119f-0x4511a9
            lowest_cost = sx16(i16[territory + 0x662 + player * 2]) ; 0x4511ab
            nearest_number = sx16(i16[territory + 0x1a])     # territory number ; 0x4511b3
        end
    end
end
territory = territory + 0x6ce                                    ; 0x4511b7
test: if territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to loop     # 0x47fb68 territory count: records 1 to the count ; 0x4511bc-0x4511d1
return nearest_number                                            ; 0x4511d3
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x4511d5-0x4511d9
```
