# 0x42836a TerritoryWorkersRestaffAfterComputerMove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42836a |
| Name | TerritoryWorkersRestaffAfterComputerMove |
| Range | 0x42836a-0x4284af 325 sha256:a1f377aeeadf03f15a13bf01ff6d5e126b663b793ca721a5b844558254492de2 |
| System | 6 |
| File | 06_buildings/0x42836a_TerritoryWorkersRestaffAfterComputerMove.md |
| Status | written |
| Build order | 1 |
| Tracker | 901 |
| Rules | B13; W5 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | none |
| Reads | territory+0x154:ptr building on each of the 36 squares (32-byte square records, 0 for none); building+0x5:i8 family; building+0x18:i8 workers |
| Writes | building+0x18:i8 workers, for each building of the territory |
| Random | none |
| Calls | 0x440114 HappyAndUnhappyColonistIcons; 0x4280c8 WorkerLimitOfBuilding |
| Called by | 0x43f65c ColonistMoveCheckAndApply |
| Data | buildings.csv |
| Tests |  |

## What it does

Re-staffs a territory from its happy colonist icons H (0x440114): every non-housing building in grid order keeps the least of its workers, what is left of H and its worker limit (0x4280c8), and H drops by that; then every housing (family 13) the same way; then what is left of H fills housing up to its limits in grid order. Unlike the automatic assignment 0x4281d3 it has no morale step for an empty territory and does not fill non-housing buildings with the leftover.

## How it is used

Called twice by the colonist move 0x43f65c (W5), on the source territory and then the destination, when its fourth argument is 0 (a move sent by a computer player, 0x445dd5); a player's drag on the map uses 0x4281d3 instead.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x24; push ebx; push esi; push edi ; 0x42836a-0x428372
ptr territory = argument 1                                       ; 0x428373
i32 happy, i32 unhappy     # locals [ebp-4] and [ebp-8], filled by the next call; unhappy is not used ; 0x428376-0x42837e
HappyAndUnhappyColonistIcons 0x440114(territory, address of happy, address of unhappy) ; 0x42837f
# pass 1: every non-housing building, in grid order, keeps the least of its workers, happy and its limit
i32 slot = 0                                                     ; 0x428384
while slot < 36 (signed)     # tested after the body             ; 0x4283e8-0x4283eb
    ptr building = u32[territory + 0x154 + slot * 32]     # the building on square slot (shift by 5 wraps) ; 0x428386-0x42838b
    if building != 0 and sx8(i8[building + 0x5]) != 13     # family 13 is housing ; 0x428392-0x42839d
        i32 workers = sx8(i8[building + 0x18])                   ; 0x42839f-0x4283a3
        if happy < workers (signed), workers = happy             ; 0x4283a6-0x4283b3
        u8[building + 0x18] = trunc8(workers)                    ; 0x4283b6-0x4283b8
        workers = sx8(i8[building + 0x18])                       ; 0x4283bb-0x4283bf
        i32 limit = call 0x4280c8(building)     # worker limit   ; 0x4283c2-0x4283c8
        if limit < workers (signed), workers = limit             ; 0x4283cb-0x4283d8
        u8[building + 0x18] = trunc8(workers)                    ; 0x4283db-0x4283dd
        happy = happy - sx8(i8[building + 0x18])                 ; 0x4283e0-0x4283e4
    end
    slot = slot + 1                                              ; 0x4283e7
end
# pass 2: every housing (family 13) the same way
slot = 0                                                         ; 0x4283ed
while slot < 36 (signed)     # tested after the body             ; 0x428451-0x428454
    building = u32[territory + 0x154 + slot * 32]                ; 0x4283ef-0x4283f4
    if building != 0 and sx8(i8[building + 0x5]) == 13           ; 0x4283fb-0x428406
        workers = sx8(i8[building + 0x18])                       ; 0x428408-0x42840c
        if happy < workers (signed), workers = happy             ; 0x42840f-0x42841c
        u8[building + 0x18] = trunc8(workers)                    ; 0x42841f-0x428421
        workers = sx8(i8[building + 0x18])                       ; 0x428424-0x428428
        limit = call 0x4280c8(building)                          ; 0x42842b-0x428431
        if limit < workers (signed), workers = limit             ; 0x428434-0x428441
        u8[building + 0x18] = trunc8(workers)                    ; 0x428444-0x428446
        happy = happy - sx8(i8[building + 0x18])                 ; 0x428449-0x42844d
    end
    slot = slot + 1                                              ; 0x428450
end
# pass 3: what is left of happy fills housing up to its limit, in grid order
slot = 0                                                         ; 0x428456
while happy != 0 and slot < 36 (signed)     # tested before the body ; 0x428458, 0x42849b-0x4284a4
    building = u32[territory + 0x154 + slot * 32]                ; 0x42845a-0x42845f
    if building != 0 and sx8(i8[building + 0x5]) == 13           ; 0x428466-0x428471
        i32 room = call 0x4280c8(building) - sx8(i8[building + 0x18]) ; 0x428473-0x428482
        if room >= happy (signed), room = happy                  ; 0x428485-0x42848f
        u8[building + 0x18] = trunc8(u8[building + 0x18] + trunc8(room)) ; 0x428492-0x428494
        happy = happy - room                                     ; 0x428497
    end
    slot = slot + 1                                              ; 0x42849a
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x4284a6-0x4284ac
```
