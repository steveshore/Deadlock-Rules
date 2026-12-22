# 0x42f9eb BattleEndCheckWithTickLimit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f9eb |
| Name | BattleEndCheckWithTickLimit |
| Range | 0x42f9eb-0x42fa99 174 sha256:71bd04bc8fda3a4e02702c49deef58f3e876ab8e5243dcbca184b9d11b2bd9a7 |
| System | 9 |
| File | 09_battles/0x42f9eb_BattleEndCheckWithTickLimit.md |
| Status | written |
| Build order | 24 |
| Tracker | 1012 |
| Rules | Formulas 20 + F20.4 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when the battle is over, 0 when it goes on |
| Reads | 0x4bfdc0:u32 battle tick; 0x4bfdc4:i32 end tick (-1 while both sides still stand); 0x4d10c4:ptr current battle record, + 0x8 (i16 attacking player), + 0x58 (ptr first battle unit); battle unit + 0x18 (u8 side: player number), + 0x30 (ptr next battle unit) |
| Writes | 0x4bfdc0:u32 battle tick + 1, only at tick 750; 0x4bfdc4:i32 end tick = battle tick + 20, when a side is first found gone; 0x4bfdcc:u32 attackers alive = 0, at tick 750 when both sides still stand; BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e3da writes each attacker it is given |
| Random | none |
| Calls | 0x42b7cd BattleIsSkipped; 0x42e3da BattleUnitLeaveFieldAndMoveToRetreatTerritory |
| Called by | 0x42c88a BattleTicksRunAndAfterEffectsApply; 0x42fa99 BattleTickMoveAndFirePhases; 0x452f95 BattleReplayFrameStep; 0x453013 BattleReplayRunToEndButton |
| Data | battle_tables.json#tables.constants |
| Tests | T3-0x42f9eb-01 |

## What it does

Says whether the battle is over (spec .65365): past tick 750 it is; at tick 750, when both sides still stand (BattleIsSkipped 0x42b7cd gives 0), every battle unit on the attacking player's side leaves the field (0x42e3da) and the attackers alive count becomes 0, then the tick goes up by 1 and the battle is over; before tick 750 it goes on while both sides stand, and once a side is gone the end tick is set to the tick + 20 (first time only) and the battle is over when the tick reaches it.

## How it is used

Called after each tick by the tick 0x42fa99 (which has already added 1 to the tick), by the live battle loop 0x42c88a, and by the replay frame 0x452f95 and End Battle 0x453013. Draw order: it draws nothing itself; BattleIsSkipped 0x42b7cd and 0x42e3da draw nothing (see the network-path note of 0x42e3da).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x42f9eb-0x42f9ee
# u32[0x4bfdc0] battle_tick: ticks run so far (the tick 0x42fa99 adds 1 before it calls this check)
if u32[0x4bfdc0] > 0x2ee (unsigned)     # past tick 750            ; 0x42f9ef-0x42f9f9
    return 1     # the battle is over                              ; 0x42f9fb
    frame pop ebx; pop ebp; ret                                    ; 0x42fa00-0x42fa02
end
if u32[0x4bfdc0] == 0x2ee     # tick 750: the time limit           ; 0x42fa03-0x42fa0d
    if BattleIsSkipped 0x42b7cd() == 0     # both sides still stand ; 0x42fa0f-0x42fa16
        ptr unit = u32[u32[0x4d10c4] + 0x58]     # current battle record: first battle unit ; 0x42fa18-0x42fa1d
        while unit != 0                                            ; 0x42fa20-0x42fa22, 0x42fa48-0x42fa4a
            u32 side = zx8(u8[unit + 0x18])     # side: player number ; 0x42fa24-0x42fa26
            u32 is_attacker = (side == sx16(i16[u32[0x4d10c4] + 0x8]))     # the battle record's attacking player ; 0x42fa29-0x42fa38
            if is_attacker != 0     # no test of alive (+0x17)     ; 0x42fa3b-0x42fa3d
                BattleUnitLeaveFieldAndMoveToRetreatTerritory 0x42e3da(unit) ; 0x42fa3f-0x42fa40
            end
            unit = u32[unit + 0x30]     # next battle unit         ; 0x42fa45
        end
        u32[0x4bfdcc] = 0     # attackers alive                    ; 0x42fa4c-0x42fa4e
    end
    u32[0x4bfdc0] = u32[0x4bfdc0] + 1     # battle tick, now 751   ; 0x42fa53
    return 1     # the battle is over                              ; 0x42fa59
    frame pop ebx; pop ebp; ret                                    ; 0x42fa5e-0x42fa60
end
if BattleIsSkipped 0x42b7cd() == 0     # both sides still stand    ; 0x42fa61-0x42fa68
    return 0     # the battle goes on                              ; 0x42fa6a
    frame pop ebx; pop ebp; ret                                    ; 0x42fa6c-0x42fa6e
end
if u32[0x4bfdc4] == 0xffffffff     # end tick not set: a side is gone from this tick on ; 0x42fa6f-0x42fa76
    u32[0x4bfdc4] = u32[0x4bfdc0] + 20     # end tick: 20 ticks from now ; 0x42fa78-0x42fa80
end
return u32[0x4bfdc0] >= u32[0x4bfdc4] (unsigned)     # 1 over, 0 goes on ; 0x42fa85-0x42fa93
frame pop ebx; pop ebp; ret                                        ; 0x42fa96-0x42fa98
```
