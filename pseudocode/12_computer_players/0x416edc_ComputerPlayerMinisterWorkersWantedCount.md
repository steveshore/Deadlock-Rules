# 0x416edc ComputerPlayerMinisterWorkersWantedCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416edc |
| Name | ComputerPlayerMinisterWorkersWantedCount |
| Range | 0x416edc-0x416fcd 241 sha256:797a02711552f2295686d2e9790192d0bf40c2eb598a9a2e42e3fb333dc59964 |
| System | 12 |
| File | 12_computer_players/0x416edc_ComputerPlayerMinisterWorkersWantedCount.md |
| Status | written |
| Build order | 1 |
| Tracker | 558 |
| Rules | F33.7 + .316235 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (player number, not read); list:ptr@[ebp+0xc] (first node of the colony's circular territory list); wanted:ptr@[ebp+0x10] (six 32-bit numbers, one per minister slot 0 to 5, filled here) |
| Returns | none |
| Reads | node + 0x0 (ptr territory record); node + 0x4 (ptr next node); territory + 0x154 + 32 x square (ptr building of each of the 36 squares, 0 none); building + 0x5 (i8 family, 13 housing), + 0xe (i8 owning minister slot, 0 to 5 counted), + 0x14 (i16 labor left, 0 finished), + 0x18 (i8 workers); 0x4b51f0-0x4b51fc:u16 worker leftover flags, one per minister slot 0 to 5 (1 when the slot's worker placement left workers unplaced) |
| Writes | wanted + 4 x slot (i32 workers the minister slot asks for, 6 entries: set to 0, then summed, then 0 again for a flagged slot) |
| Random | none |
| Calls | 0x45f34c; 0x4280c8 WorkerLimitOfBuilding |
| Called by | 0x416fcd LaborMinisterFreeWorkersShareOut |
| Data | none |
| Tests | T3-0x416edc-01 |

## What it does

Counts, per minister slot 0 to 5, the workers it asks for over the buildings it owns other than housing in all the colony's territories (spec .316235): a finished building (labor left 0) adds its worker limit (0x4280c8) less its workers; one with more than 10 labor left adds the smaller of 4 and (labor left + 24) / 25 (signed, rounds toward zero) less its workers; one with 1 to 10 labor left adds nothing. Then a slot whose worker leftover flag (0x4b51f0) is set asks for 0.

## How it is used

Called once by Labor's worker sharing 0x416fcd (F33.7), with the totals clamped against the workers given (0x4b51fc) before the free workers are shared out.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x416edc-0x416ee4
ptr node = argument 2     # first node of the colony's circular territory list ; 0x416ee5
ptr first_node = node                                        ; 0x416ee8
call 0x45f34c(argument 3, 0, 0x18)     # memset: wanted[0 to 5] = 0 (six 32-bit numbers) ; 0x416eeb-0x416ef7
while node != first_node     # tested at the end of each pass; the first pass always runs ; 0x416fa0-0x416fa3
    ptr territory = u32[node]     # node + 0: territory record ; 0x416efa-0x416efc
    i32 square = 0                                           ; 0x416eff
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416f94-0x416f97
        ptr building = u32[territory + 0x154 + square * 32]     # building on the square, 0 = none ; 0x416f01-0x416f09
        if building != 0 and sx8(i8[building + 0x5]) != 13 and i8[building + 0xe] >= 0 (signed) and sx8(i8[building + 0xe]) < 6 (signed)     # not housing (family 13); owned by minister slot 0 to 5 ; 0x416f10-0x416f2a
            i32 minister = sx8(i8[building + 0xe])           ; 0x416f6b, 0x416f89
            if u16[building + 0x14] == 0     # labor left 0: finished ; 0x416f2c-0x416f31
                i32 limit = WorkerLimitOfBuilding 0x4280c8(building) ; 0x416f7d-0x416f7e
                i32[argument 3 + minister * 4] = i32[argument 3 + minister * 4] + limit - sx8(i8[building + 0x18])     # limit minus workers ; 0x416f83-0x416f87, 0x416f8d-0x416f90
            else if i16[building + 0x14] <= 10 (signed)     # little labor left: nothing wanted ; 0x416f33-0x416f38
                argument 3 = argument 3 + 0     # an add of 0, no effect ; 0x416f77-0x416f7b
            else
                i32 site_need = (sx16(i16[building + 0x14]) + 24) / 25     # signed, rounds toward zero; quotient kept ; 0x416f3a-0x416f49
                i32 four = 4                                 ; 0x416f4c
                i32 wanted_here = four if four < site_need (signed), else site_need     # the smaller of 4 and site_need, picked through the address of one of the two locals ; 0x416f53-0x416f63
                i32[argument 3 + minister * 4] = i32[argument 3 + minister * 4] + wanted_here - sx8(i8[building + 0x18])     # minus workers ; 0x416f65-0x416f69, 0x416f6f-0x416f75
            end
        end
        square = square + 1                                  ; 0x416f93
    end
    node = u32[node + 0x4]     # next node                   ; 0x416f9d
end
i32 slot = 0                                                 ; 0x416fa9
while slot < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x416fbf-0x416fc2
    if u16[0x4b51f0 + slot * 2] != 0     # this minister's worker placement left workers unplaced ; 0x416fab-0x416fb4
        i32[argument 3 + slot * 4] = 0                       ; 0x416fb6-0x416fbb
    end
    slot = slot + 1                                          ; 0x416fbe
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x416fc4-0x416fca
```
