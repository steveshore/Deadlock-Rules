# 0x412795 ComputerPlayerPowerShareDistribute
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412795 |
| Name | ComputerPlayerPowerShareDistribute |
| Range | 0x412795-0x412944 431 sha256:ed1b7fe3e12a6ee27cefa4c6df42652c8f4419acb43b5b9d1373de5579944da4 |
| System | 12 |
| File | 12_computer_players/0x412795_ComputerPlayerPowerShareDistribute.md |
| Status | written |
| Build order | 0 |
| Tracker | 483 |
| Rules | F33.6 (.307607) |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); spare_power:i32@[ebp+0xc] (the allocator's power figure less all ministers' upkeep grants, granted amount 11; lowered in place as shares are given) |
| Returns | none |
| Reads | 0x4b53bc:i32 pending power-share winner (-1 = none); 0x4b5368:i16 power-share counters, 6 per player (player x 12 + slot x 2); 0x4ed566 player record + 0x5a minister slots (player x 0x25e + slot x 0x56): slot + 0x1:i8 weight, + 0x24:i16 upkeep grant (granted value 11), + 0x3c:i16 upkeep request (requested value 11), + 0x3e:i16 power share |
| Writes | 0x4b53bc:i32 pending power-share winner (-1 at entry and after each covered winner; the uncovered winner's slot when sharing stops); 0x4b5368:i16 power-share counters (each short minister's counter rises by its weight, at least 1, per round; the covered winner's loses 100; 16-bit, wraps); 0x4ed566 slot + 0x3e:i16 power share (the covered winner's shortfall added) |
| Random | none |
| Calls | none |
| Called by | 0x412aa2 ComputerPlayerBudgetAllocate |
| Data | none |
| Tests | T3-0x412795-01 |

## What it does

Shares the colony's spare power among the ministers whose upkeep grant plus power share is below their upkeep request (spec F33.6 .307607). It starts only when the spare is above 0 and one such minister has a weight above 1; then in each round every short minister's counter rises by its weight (at least 1), the highest counter of 100 or more wins (the earlier slot on ties), and when the spare covers the winner's whole shortfall it is added to the winner's power share, taken from the spare and the counter loses 100; it stops when the spare is used up, no one is short, or a winner's shortfall is larger than the spare left (the counters are kept). Nothing ever clears the counters: not a load, not a new game; they start at 0 when the program starts.

## How it is used

The allocator 0x412aa2 calls it last (0x412db4), with its power figure less the total of all ministers' upkeep grants (granted amount 11 from the sum at 0x412bec, subtracted at 0x412dad), not their requests.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x412795-0x41279d
i32 player = argument 1                                          ; 0x41279e
i32[0x4b53bc] = -1     # pending winner: none                    ; 0x4127a1
if argument 2 <= 0 (signed), go to exit     # argument 2 = spare power ; 0x4127ab-0x4127af
i32 keep_sharing = 0                                             ; 0x4127b5
if i32[0x4b53bc] != -1     # never true: set to -1 just above    ; 0x4127b7-0x4127be
    keep_sharing = 1     # then to check                         ; 0x4127c0-0x4127c5
else
    i32 slot_index = 0                                           ; 0x4127c7
    while slot_index < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x412801-0x412804
        ptr slot = player * 0x25e + slot_index * 0x56 + 0x4ed566     # minister slot at player record + 0x5a (signed products, lower 32 bits kept) ; 0x4127c9-0x4127d4
        i32 weight = sx8(i8[slot + 0x1])     # kept at [ebp-4]   ; 0x4127da-0x4127de
        if weight > 1 (signed) and sx16(i16[slot + 0x24]) + sx16(i16[slot + 0x3e]) < sx16(i16[slot + 0x3c]) (signed)     # upkeep grant + power share below the upkeep request ; 0x4127e1-0x4127f7
            keep_sharing = 1                                     ; 0x4127f9
            go to check     # leaves the loop                    ; 0x4127fe
        end
        slot_index = slot_index + 1                              ; 0x412800
    end
end
check: if keep_sharing == 0, go to exit                          ; 0x412806-0x412808
while keep_sharing != 0     # tested at the end of each pass; the first pass always runs ; 0x412933-0x412935
    i32 best_counter = 0     # kept at [ebp-8]                   ; 0x41280e-0x412810
    i32 winner = -1     # kept at [ebp-0xc]                      ; 0x412813
    if i32[0x4b53bc] != -1     # never true: every pass that reaches here left it at -1 ; 0x41281a-0x412821
        winner = i32[0x4b53bc]     # then to the winner step     ; 0x412823-0x41282b
    else
        keep_sharing = 0                                         ; 0x412830
        slot_index = 0                                           ; 0x412832
        while slot_index < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4128c4-0x4128c7
            slot = player * 0x25e + slot_index * 0x56 + 0x4ed566     # minister slot ; 0x412834-0x41283f
            weight = sx8(i8[slot + 0x1])     # kept at [ebp-4]   ; 0x412845-0x412849
            if sx16(i16[slot + 0x24]) + sx16(i16[slot + 0x3e]) < sx16(i16[slot + 0x3c]) (signed)     # upkeep grant + power share below the upkeep request ; 0x41284c-0x41285c
                keep_sharing = 1                                 ; 0x41285e
                i32 one = 1     # kept at [ebp-0x10]             ; 0x412863
                u16 step = trunc16(weight) when one <= weight (signed), else trunc16(one)     # the weight, at least 1 ; 0x41286a-0x41287a
                ptr counters = player * 12 + 0x4b5368     # 6 counters of 16 bits per player ; 0x41287d-0x412880
                i16[counters + slot_index * 2] = trunc16(i16[counters + slot_index * 2] + step)     # wraps at 16 bits ; 0x412887
                if i16[counters + slot_index * 2] >= 100 (signed) and sx16(i16[counters + slot_index * 2]) > best_counter (signed)     # the counters address is computed again each time ; 0x41288b-0x4128ad
                    best_counter = sx16(i16[counters + slot_index * 2])     ; 0x4128af-0x4128bd
                    winner = slot_index     # ties keep the earlier slot ; 0x4128c0
                end
            end
            slot_index = slot_index + 1                          ; 0x4128c3
        end
    end
    if winner != -1                                              ; 0x4128cd-0x4128d1
        ptr winner_slot = player * 0x25e + winner * 0x56 + 0x4ed566     # signed products, lower 32 bits kept ; 0x4128d3-0x4128df
        i32 shortfall = sx16(i16[winner_slot + 0x3c]) - (sx16(i16[winner_slot + 0x24]) + sx16(i16[winner_slot + 0x3e]))     # upkeep request less grant and power share; the sum passes through the stack ; 0x4128e5-0x4128f5
        if shortfall <= argument 2 (signed)     # the spare power covers it ; 0x4128f7-0x4128fa
            i16[0x4b5368 + player * 12 + winner * 2] = trunc16(i16[0x4b5368 + player * 12 + winner * 2] - 100)     # the winner's counter loses 100 ; 0x4128fc-0x412909
            argument 2 = argument 2 - shortfall     # spare power left ; 0x41290e
            i16[winner_slot + 0x3e] = trunc16(i16[winner_slot + 0x3e] + shortfall)     # power share ; 0x412911
            if argument 2 <= 0 (signed), keep_sharing = 0        ; 0x412915-0x41291b
            i32[0x4b53bc] = -1     # then to the loop test       ; 0x41291d-0x412927
        else
            i32[0x4b53bc] = winner     # pending winner; nothing reads it before the next call sets -1 ; 0x412929-0x41292c
            keep_sharing = 0     # sharing stops for this turn; the counters are kept ; 0x412931
        end
    end
end
exit: frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x41293b-0x412941
```
