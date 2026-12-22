# 0x43ff99 DefectionTargetTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ff99 |
| Name | DefectionTargetTerritory |
| Range | 0x43ff99-0x440045 172 sha256:50a6c0a72ac2bed22b255852c4dd8c115abf07b76882ae302da6a585953875fa |
| System | 5 |
| File | 05_colonists/0x43ff99_DefectionTargetTerritory.md |
| Status | written |
| Build order | 4 |
| Tracker | 1364 |
| Rules | F28.3 (.188461) |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record the colonists leave) |
| Returns | ptr@eax territory record that receives the defectors, or 0 when there is none (also when the territory has no owner) |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number for the loop end); 0x4f2aec:territory 1 record, the loop start (the address is used as a number); territory + 0x20 (i8 owner, -1 none); candidate + 0x1c (u32 flags, bit 0x1000 << owner = reached by the owner's route search), + 0x1d (u8, bit 0 = flags bit 0x100 unusable slot), + 0x20 (i8 owner), + 0x7e (u8 cell count, 0 = not in use), + 0x662 + 2 x owner (i16 route cost for the owner) |
| Writes | none (the route search 0x422f48 it calls writes the reached marks and route costs) |
| Random | none |
| Calls | 0x422f48 ReachableTerritoriesSearch |
| Called by | 0x4401ae RiotsAndDefectionsInTerritory |
| Data | none |
| Tests | T3-0x43ff99-01 |

## What it does

Chooses where defecting colonists go (spec F28.3): when the territory has an owner, it runs the route search 0x422f48 from it for that owner (range 500, mode 3, mark bit 0x1000 << owner), then over territories 1 to the territory count picks the one owned by another colony, in use, not an unusable slot and reached by the search, with the lowest route cost below 1,000 (a strict compare, so the first in map order wins a tie). It returns 0 when there is none or the territory has no owner.

## How it is used

Called by the defection step of 0x4401ae with the settled territory; a result of 0 means nobody defects.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x43ff99-0x43ff9e
ptr territory = argument 1     # the territory colonists leave        ; 0x43ff9f
ptr best = 0                                                         ; 0x43ffa2
if sx8(i8[territory + 0x20]) owner + 1 != 0     # the territory has an owner ; 0x43ffa4-0x43ffa9
    i32 best_cost = 1000                                             ; 0x43ffaf
    u32 reached_mask = 0x1000 << u8[territory + 0x20]     # shift count is the owner's low 5 bits ; 0x43ffb4-0x43ffbc
    call 0x422f48(territory, 500, 3, sx8(i8[territory + 0x20]), reached_mask)     # route search for the owner: range 500, mode 3; result not used ; 0x43ffbe-0x43ffcc
    ptr candidate = 0x4f2aec     # territory record 1; then jumps to the loop test ; 0x43ffd1-0x43ffd6
    while candidate <= 0x4f241e + sx16(i16[0x47fb68]) territory_count * 0x6ce (unsigned)     # territories 1 to the territory count; product signed, lower 32 bits; tested before each pass ; 0x440025-0x44003a
        if u8[candidate + 0x20] != u8[territory + 0x20]     # another owner ; 0x43ffd8-0x43ffde
            if sx8(i8[candidate + 0x20]) + 1 != 0     # owned        ; 0x43ffe0-0x43ffe5
                if u8[candidate + 0x7e] != 0     # territory in use (cell count) ; 0x43ffe7-0x43ffeb
                    if u8[candidate + 0x1d] & 1 == 0     # not an unusable slot (flags bit 0x100) ; 0x43ffed-0x43fff1
                        if (0x1000 << u8[territory + 0x20]) & u32[candidate + 0x1c] != 0     # reached by this route search ; 0x43fff3-0x440000
                            if sx16(i16[candidate + 0x662 + sx8(i8[territory + 0x20]) * 2]) < best_cost (signed)     # route cost for the owner; a tie keeps the earlier one ; 0x440002-0x440010
                                best_cost = sx16(i16[candidate + 0x662 + sx8(i8[territory + 0x20]) * 2]) ; 0x440012-0x440016
                                best = candidate                     ; 0x44001e
                            end
                        end
                    end
                end
            end
        end
        candidate = candidate + 0x6ce     # next territory record      ; 0x440020
    end
end
return best     # territory record, or 0 when none                   ; 0x44003c
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                      ; 0x44003e-0x440042
```
