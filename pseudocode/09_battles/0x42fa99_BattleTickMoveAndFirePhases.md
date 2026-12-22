# 0x42fa99 BattleTickMoveAndFirePhases
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42fa99 |
| Name | BattleTickMoveAndFirePhases |
| Range | 0x42fa99-0x42fb6c 211 sha256:d610dfbfaca7e3f245e997e4383bfda15fa637d888e428aa12b56e5af954e4da |
| System | 9 |
| File | 09_battles/0x42fa99_BattleTickMoveAndFirePhases.md |
| Status | written |
| Build order | 25 |
| Tracker | 1013 |
| Rules | F20.2 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when the battle goes on, 0 when it is over (the opposite of 0x42f9eb) |
| Reads | 0x4d10c4:ptr current battle record, + 0x58 (ptr first battle unit); 0x4d10c8:ptr first battle unit of the phase's waiting list (units whose move or fire countdown is 0, linked by unit + 0x34; the address is also held as a number); battle unit + 0x17 (u8 alive), + 0x20 (u8 move countdown, 255 never acts), + 0x21 (u8 fire countdown, 255 never acts), + 0x30 (ptr next battle unit); 0x4bfdc0:u32 battle tick |
| Writes | 0x4d10c8:ptr first battle unit of the phase's waiting list (0 at the start of each phase, then the first waiting unit; BattleWaitingListTakeNextActingUnit 0x42ed4e takes units out of it); battle unit + 0x20 (u8 move countdown - 1 when above 0), + 0x21 (u8 fire countdown - 1 when above 0), + 0x34 (ptr next unit in the waiting list, 0 for the last); 0x4bfdc0:u32 battle tick + 1 |
| Random | none |
| Calls | 0x42ed4e BattleWaitingListTakeNextActingUnit; 0x42e5ab BattleUnitMoveStep; 0x42eaec BattleUnitFireStep; 0x42b7cd BattleIsSkipped; 0x42f9eb BattleEndCheckWithTickLimit |
| Called by | 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x452f95 BattleReplayFrameStep; 0x453013 BattleReplayRunToEndButton |
| Data | none |
| Tests | T3-0x42fa99-01 |

## What it does

Runs one battle tick (spec F20.2 .234791): each living unit, in battle-list order, whose move countdown is neither 255 nor above 0 joins the waiting list and an above-0 countdown drops by 1; the waiting units then move one by one in acting order (0x42ed4e, then the move step 0x42e5ab); the same is done with the fire countdown, and the waiting units fire (BattleUnitFireStep 0x42eaec) until the list is empty or a side is gone (BattleIsSkipped 0x42b7cd). Then the tick goes up by 1 and the end check 0x42f9eb decides whether the battle goes on.

## How it is used

Called in a loop by the live battle 0x42c88a, by the replay frame 0x452f95 and by End Battle 0x453013. Draw order: it draws nothing itself; in each tick, first, for each moving unit in acting order, the draws of the move step 0x42e5ab (its call tree reaches the battle seed through the target choice 0x42da92 and the first generator through replay-only effects; see that routine), then, for each firing unit in acting order, the draws of BattleUnitFireStep 0x42eaec in the order its file gives (target choice, its fire-delay battle-seed step, replay-only effects, BattleShotHitRoll 0x42e982, hit effects); BattleWaitingListTakeNextActingUnit 0x42ed4e, BattleIsSkipped 0x42b7cd and BattleEndCheckWithTickLimit 0x42f9eb draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x42fa99-0x42fa9d
ptr waiting_list = 0x4d10c8     # u32[0x4d10c8]: first battle unit of the phase's waiting list (linked by unit + 0x34) ; 0x42fa9e
# move phase: build the waiting list
u32[waiting_list] = 0                                              ; 0x42faa3-0x42faa5
ptr unit = u32[u32[0x4d10c4] + 0x58]     # current battle record: first battle unit ; 0x42faa7-0x42faac
# ebx last: the last unit added to the list, set before its first read
while unit != 0                                                    ; 0x42faaf-0x42fab1, 0x42fae2-0x42fae4
    if u8[unit + 0x17] != 0 and u8[unit + 0x20] != 0xff     # alive, and the move countdown is not 255 ; 0x42fab3-0x42fabd
        if u8[unit + 0x20] > 0 (unsigned)                          ; 0x42fabf-0x42fac3
            u8[unit + 0x20] = trunc8(u8[unit + 0x20] - 1)     # move countdown; then jumps to the next unit ; 0x42fac5-0x42fac8
        else
            if u32[waiting_list] == 0                              ; 0x42faca-0x42facd
                u32[waiting_list] = unit     # first in the list   ; 0x42facf
                ptr last = unit     # then jumps past the else  ; 0x42fad1-0x42fad3
            else
                u32[last + 0x34] = unit     # after the last one   ; 0x42fad5
                last = unit                                        ; 0x42fad8
            end
            u32[last + 0x34] = 0     # the list ends here          ; 0x42fada-0x42fadc
        end
    end
    unit = u32[unit + 0x30]     # next battle unit                 ; 0x42fadf
end
# move phase: every waiting unit moves, in acting order
while u32[waiting_list] != 0     # entered at this test             ; 0x42fae6, 0x42faf3-0x42faf6
    ptr mover = BattleWaitingListTakeNextActingUnit 0x42ed4e()     ; 0x42fae8
    BattleUnitMoveStep 0x42e5ab(mover)     # the battle move step                ; 0x42faed-0x42faee
end
# fire phase: build the waiting list
u32[waiting_list] = 0                                              ; 0x42faf8-0x42fafa
unit = u32[u32[0x4d10c4] + 0x58]     # first battle unit           ; 0x42fafc-0x42fb01
while unit != 0                                                    ; 0x42fb04-0x42fb06, 0x42fb37-0x42fb39
    if u8[unit + 0x17] != 0 and u8[unit + 0x21] != 0xff     # alive, and the fire countdown is not 255 ; 0x42fb08-0x42fb12
        if u8[unit + 0x21] > 0 (unsigned)                          ; 0x42fb14-0x42fb18
            u8[unit + 0x21] = trunc8(u8[unit + 0x21] - 1)     # fire countdown; then jumps to the next unit ; 0x42fb1a-0x42fb1d
        else
            if u32[waiting_list] == 0                              ; 0x42fb1f-0x42fb22
                u32[waiting_list] = unit                           ; 0x42fb24
                last = unit     # then jumps past the else          ; 0x42fb26-0x42fb28
            else
                u32[last + 0x34] = unit                            ; 0x42fb2a
                last = unit                                        ; 0x42fb2d
            end
            u32[last + 0x34] = 0                                   ; 0x42fb2f-0x42fb31
        end
    end
    unit = u32[unit + 0x30]                                        ; 0x42fb34
end
# fire phase: waiting units fire in acting order until the list is empty or a side is gone
while u32[waiting_list] != 0 and BattleIsSkipped 0x42b7cd() == 0     # entered at this test ; 0x42fb3b, 0x42fb48-0x42fb54
    ptr shooter = BattleWaitingListTakeNextActingUnit 0x42ed4e()   ; 0x42fb3d
    BattleUnitFireStep 0x42eaec(shooter)                           ; 0x42fb42-0x42fb43
end
u32[0x4bfdc0] = u32[0x4bfdc0] + 1     # battle tick                ; 0x42fb56
u32 is_over = BattleEndCheckWithTickLimit 0x42f9eb()               ; 0x42fb5c
return (is_over == 0)     # 1 the battle goes on, 0 it is over (cmp 1, sbb, neg) ; 0x42fb61-0x42fb66
frame pop esi; pop ebx; pop ebp; ret                               ; 0x42fb68-0x42fb6b
```
