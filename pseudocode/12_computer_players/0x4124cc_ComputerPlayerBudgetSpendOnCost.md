# 0x4124cc ComputerPlayerBudgetSpendOnCost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4124cc |
| Name | ComputerPlayerBudgetSpendOnCost |
| Range | 0x4124cc-0x412555 137 sha256:fc367023f1eb85efa460c6b54c1ceaef9246ea30bba5a13bee99f60b217110e8 |
| System | 12 |
| File | 12_computer_players/0x4124cc_ComputerPlayerBudgetSpendOnCost.md |
| Status | written |
| Build order | 0 |
| Tracker | 477 |
| Rules | F33.6 |
| Arguments | stdcall ret 8; slot:ptr@[ebp+8] (minister slot); cost:ptr@[ebp+0xc] (price record: + 4 + 4 x r amount of resource r) |
| Returns | none |
| Reads | slot + 0xe (i16 x 11 granted amounts); cost + 0x4 (i32 x 11); 0x4b51c4:i32 shared budget pool, 11 amounts |
| Writes | 0x4b51c4:i32 shared budget pool, 11 amounts; slot + 0xe (i16 x 11 granted amounts) |
| Random | none |
| Calls | none |
| Called by | 0x41372f ComputerPlayerMinisterBuildingPlace; 0x41a430 WarMinisterUnitsQueueInBuildings |
| Data | none |
| Tests |  |

## What it does

Pays a cost out of a minister's budget, resource by resource (0 to 10): when the grant is below the cost, the shortfall (cost - grant) is taken from the shared pool 0x4b51c4, floored at 0; then the grant becomes grant - cost, floored at 0 (stored as 16 bits). The upkeep 16-bit value (11) is not touched.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x4124cc-0x4124d4
ptr cost = argument 2     # price record: + 4 + 4 x r amount of resource r ; 0x4124d5
ptr slot = argument 1     # minister slot                        ; 0x4124d8
ptr grant_left_address = address of local_0xc                    ; 0x4124db
i32 resource = 0                                                 ; 0x4124de
while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4124e0
    if sx16(i16[slot + 0xe + resource * 2]) < i32[cost + 0x4 + resource * 4] (signed)     # the grant does not cover this resource ; 0x4124e0-0x4124e9
        i32 shortfall = i32[cost + 0x4 + resource * 4] - sx16(i16[slot + 0xe + resource * 2]) ; 0x4124eb-0x4124f4
        i32 pool_left = i32[0x4b51c4 + resource * 4] - shortfall     # local_0x4; 0x4b51c4 shared pool, 11 32-bit amounts ; 0x4124f6-0x4124ff
        i32 zero = 0     # local_0x8                             ; 0x412502-0x412504
        if zero > pool_left (signed), pool_left = zero     # takes the address of the larger and reads it: max(pool_left, 0) ; 0x412507-0x412517
        i32[0x4b51c4 + resource * 4] = pool_left                 ; 0x412519
    end
    i32 grant_left = sx16(i16[slot + 0xe + resource * 2]) - i32[cost + 0x4 + resource * 4]     # local_0xc ; 0x412520-0x412529
    i32 zero_two = 0     # local_0x10                            ; 0x41252b-0x41252d
    if zero_two > grant_left (signed), grant_left = zero_two     # max(grant_left, 0), read through its address ; 0x412530-0x41253e
    i16[slot + 0xe + resource * 2] = trunc16(grant_left)         ; 0x412541
    resource = resource + 1                                      ; 0x412546
end     # loop test resource < 11 (signed)                       ; 0x412547-0x41254a
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8    ; 0x41254c-0x412552
```
