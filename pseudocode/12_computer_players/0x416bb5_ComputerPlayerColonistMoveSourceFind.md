# 0x416bb5 ComputerPlayerColonistMoveSourceFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416bb5 |
| Name | ComputerPlayerColonistMoveSourceFind |
| Range | 0x416bb5-0x416c0d 88 sha256:78881717b083a661710cd65c5f6a086006b3d58f719542628ab747e2f4f9c913 |
| System | 12 |
| File | 12_computer_players/0x416bb5_ComputerPlayerColonistMoveSourceFind.md |
| Status | written |
| Build order | 1 |
| Tracker | 553 |
| Rules | F33.7 + .299937 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number, for its treasury); destination:ptr@[ebp+0xc] (territory record that would receive the colonists); list:ptr@[ebp+0x10] (first node of the colony's circular territory list; the callers pass 0x4b4d60 or the list they were given) |
| Returns | ptr@eax the first listed territory record that can give 100 colonists, or 0 when none |
| Reads | node + 0x0 (ptr territory record); node + 0x4 (ptr next node); territory + 0x30 (i16 population) of each listed territory and of the destination; territory + 0x1c (u8 flags, bit 0x20 plague); 0x4ed518:i32 player records + 0xc treasury (0x25e-byte records from 0x4ed50c) |
| Writes | none |
| Random | none |
| Calls | 0x42868d IdleWorkersInTerritory |
| Called by | 0x41468f ComputerPlayerFarmsStaffUntilFoodNeedCovered; 0x416c7c ComputerPlayerPowerPlantsStaff; 0x4170ea ComputerPlayerMinisterWorkersPlace; 0x417361; 0x417800 ComputerPlayerOpeningScriptRun; 0x418f43 LaborMinisterBuildingsStaff |
| Data | none |
| Tests | T3-0x416bb5-01 |

## What it does

Walks the colony's circular territory list from its first node and returns the first territory with a population above 300, no plague (+0x1c bit 0x20) and at least one idle worker (0x42868d); when the destination's population is 400 or more, a territory qualifies only while the player's treasury is above 400 (spec .299937). Returns 0 when no territory qualifies.

## How it is used

Gives the source of the 100-colonist move (command 30, 0x445dd5) that the computer player makes when a worker cannot be placed for want of an idle colonist (0x428741 failed): in the worker placement 0x4170ea, Labor's staffing 0x418f43, the opening script runner 0x417800, the food step 0x41468f, the power step 0x416c7c and 0x417361; most of these sites first check that at least 25 credits are at hand.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi  ; 0x416bb5-0x416bba
ptr node = argument 3     # first node of the colony's circular territory list ; 0x416bbb
ptr first_node = node                                        ; 0x416bbe
while node != first_node     # tested at the end of each pass; the first pass always runs ; 0x416c00-0x416c02
    ptr source = u32[node]     # node + 0: territory record  ; 0x416bc0
    if i16[source + 0x30] > 300 (signed)     # population ; 0x416bc2-0x416bc8
        ptr destination = argument 2                         ; 0x416bca
        if i16[destination + 0x30] < 400 (signed) or i32[0x4ed518 + argument 1 * 0x25e] > 400 (signed)     # destination population; else the player's treasury (player record + 0xc) ; 0x416bcd-0x416be7
            if (u8[source + 0x1c] & 0x20) == 0     # no plague ; 0x416be9-0x416bed
                i32 idle = IdleWorkersInTerritory 0x42868d(source) ; 0x416bef-0x416bf0
                if idle > 0 (signed)                         ; 0x416bf5-0x416bf7
                    return source     # jumps to the frame exit ; 0x416bf9-0x416bfb
                end
            end
        end
    end
    node = u32[node + 0x4]     # next node; the loop test follows ; 0x416bfd
end
return 0                                                     ; 0x416c04
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc     # returns the territory in eax ; 0x416c06-0x416c0a
```
