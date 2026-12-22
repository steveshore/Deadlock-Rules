# 0x416fcd LaborMinisterFreeWorkersShareOut
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x416fcd |
| Name | LaborMinisterFreeWorkersShareOut |
| Range | 0x416fcd-0x4170ea 285 sha256:4f8fd4051775c9ffd5117612e5b75cc8eba98b4812219b31ebf8b8838784efc2 |
| System | 12 |
| File | 12_computer_players/0x416fcd_LaborMinisterFreeWorkersShareOut.md |
| Status | written |
| Build order | 2 |
| Tracker | 559 |
| Rules | F33.7 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); list:ptr@[ebp+0xc] (first entry of the colony's circular territory list; every caller passes 0x4b4d60) |
| Returns | none |
| Reads | 0x4ed567:i8 player records + 0x5a minister slots + 0x1 weight (0x4ed50c + 0x25e x player + 0x56 x slot, slots 0 to 5); 0x4ed5a8:u16 minister slot + 0x42 workers given (same records); 0x4b51fc:i16 workers handed to each minister slot 0 to 5 and not yet placed (6 entries, to 0x4b5208) |
| Writes | 0x4b51fc:i16 workers handed to each minister slot 0 to 5 and not yet placed (first cut to the slot's request, then 1 added per worker handed out); 0x4ed5a8:u16 minister slot + 0x42 workers given (1 added per worker handed out) |
| Random | none |
| Calls | 0x45f34c; 0x416c2c ComputerPlayerFreeWorkersCount; 0x416edc ComputerPlayerMinisterWorkersWantedCount |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn; 0x412aa2 ComputerPlayerBudgetAllocate; 0x416b34 ComputerPlayerLastStaffingRun |
| Data | none |
| Tests | T3-0x416fcd-01 |

## What it does

Hands the colony's free workers to the six minister slots one at a time (spec F33.7): free = the workers at home in housing (0x416c2c) less the workers already handed to each slot and not yet placed (0x4b51fc, each first cut to the slot's request from 0x416edc). Then, round after round while free is above 0, each slot whose request is not 0 adds its weight (slot + 1) to its counter (the counters start at 0 at each call), and the slot whose counter is highest and at least 100 (the earlier slot on a tie) loses 100 from it and gets one worker (+ 1 at slot + 0x42 and at 0x4b51fc, its request - 1, free - 1); a round with no counter at 100 hands out nothing; it stops when free reaches 0, no slot is asking, or every asking slot has weight 0. The weight is signed (0x417014): a weight of 128 to 255 set in the Minister Stats dialog is -128 to -1, and while only such slots ask the rounds give nothing until the slot's counter wraps past -2,147,483,648 (about 2^31 / the weight's size rounds), after which that slot wins every round.

## How it is used

The allocator 0x412aa2 clears 0x4b51fc and calls it first (0x412d8c-0x412da5); each personality's turn calls it again after the minister orders (phase 1), and the last staffing 0x416b34 once more, so each later call shares only what the staffing in between (0x4170ea, which lowers 0x4b51fc as it places workers) left free. Slots: 0 Defense, 1 War, 2 Government, 3 Commerce, 4 Technology, 5 Labor.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54; push ebx; push esi ; 0x416fcd-0x416fd4
ptr list = argument 2     # the colony's territory list (0x4b4d60 at every call site) ; 0x416fd5
call 0x45f34c(address of i32 counter[6] at [ebp - 0x3c], 0, 0x18)     # memset: the six weighted counters start at 0 ; 0x416fd8-0x416fe5
i32 free = ComputerPlayerFreeWorkersCount 0x416c2c(argument 1, list)     # workers at home in the colony's housing ; 0x416fe8-0x416ff1
ComputerPlayerMinisterWorkersWantedCount 0x416edc(argument 1, list, address of i32 wanted[6] at [ebp - 0x24])     # each minister slot's request ; 0x416ff4-0x416ffc
i32 slot = 0 ; 0x417001
while slot < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x417043-0x417046
    i32 weight[slot] = sx8(i8[0x4ed567 + argument 1 * 0x25e + slot * 0x56])     # array at [ebp - 0x54]; minister slot + 1 weight ; 0x417003-0x417018
    if sx16(i16[0x4b51fc + slot * 2]) > wanted[slot] (signed)     # workers handed out and not yet placed, more than the request ; 0x41701c-0x417028
        i16[0x4b51fc + slot * 2] = trunc16(wanted[slot])     # cut to the request ; 0x41702a-0x41702f
    end
    free = free - sx16(i16[0x4b51fc + slot * 2]) ; 0x417037-0x41703f
    slot = slot + 1 ; 0x417042
end
while free > 0 (signed)     # tested before the first pass and at the end of each pass ; 0x417048-0x41704c, 0x4170d8-0x4170dc
    i32 best_counter = 0 ; 0x417052
    i32 best_slot = -1 ; 0x417054
    i32 weights_or = 0 ; 0x417057-0x417059
    i32 any_asking = 0 ; 0x41705c
    slot = 0 ; 0x41705f
    while slot < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x417099-0x41709c
        if wanted[slot] == 0 ; 0x417061-0x417066
            weight[slot] = 0     # a minister asking for nothing drops out for the rest of the call ; 0x417068-0x41706e
        else
            any_asking = 1     # any request not 0, a negative one too ; 0x417070
        end
        weights_or = weights_or | weight[slot] ; 0x417077-0x41707b
        counter[slot] = counter[slot] + sx16(trunc16(weight[slot])) ; 0x41707e-0x417081
        if counter[slot] >= 100 (signed) and counter[slot] > best_counter (signed)     # the earlier slot wins a tie ; 0x417085-0x417090
            best_counter = counter[slot] ; 0x417092
            best_slot = slot ; 0x417096
        end
        slot = slot + 1 ; 0x417098
    end
    if any_asking == 0, go to done ; 0x41709e-0x4170a2
    if weights_or == 0, go to done     # every minister still asking has weight 0 ; 0x4170a4-0x4170a8
    if best_slot != -1 ; 0x4170aa-0x4170ad
        counter[best_slot] = counter[best_slot] - 100 ; 0x4170af
        free = free - 1 ; 0x4170b4
        u16[0x4ed5a8 + argument 1 * 0x25e + best_slot * 0x56] = trunc16(u16[0x4ed5a8 + argument 1 * 0x25e + best_slot * 0x56] + 1)     # minister slot + 0x42 workers given ; 0x4170b7-0x4170c8
        u16[0x4b51fc + best_slot * 2] = trunc16(u16[0x4b51fc + best_slot * 2] + 1)     # workers to place this turn ; 0x4170cc
        wanted[best_slot] = wanted[best_slot] - 1 ; 0x4170d4
    end
end
done: frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x4170e2-0x4170e7
```
