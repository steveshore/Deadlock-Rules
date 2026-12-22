# 0x450634 ComputerTaskForceAttackCommittedBattleOrdersSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450634 |
| Name | ComputerTaskForceAttackCommittedBattleOrdersSet |
| Range | 0x450634-0x4506ff 203 sha256:e2c326c4578341462fe2c65d66746979c0d1c7765509bc5cd9a6820465b4d108 |
| System | 12 |
| File | 12_computer_players/0x450634_ComputerTaskForceAttackCommittedBattleOrdersSet.md |
| Status | written |
| Build order | 24 |
| Tracker | 1787 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (the Attack or Suicide task-force record, 0x84 bytes) |
| Returns | none (eax is left as the last call left it) |
| Reads | task_force + 0x24 + 2 x slot (i16 member value, above 0 a unit's number, 16 slots); task_force + 0x44 + 4 x slot (ptr member unit, 16 slots); unit + 0x25 (i8 mission, 13 to 19 Transfer) |
| Writes | unit + 0x24 (u8 battle order: 2 Juggernaut, 1 Berserk or 3 Attack Units Only); unit + 0x26 (u8 retreat %: 100, or 50 to 99 with Attack Units Only); unit + 0x25 (u8 mission, set to 0 none when it was a covert mission 1 to 6) |
| Random | first generator xN @0x4506b7 loop |
| Calls | 0x450353 ComputerTaskForceAttackBattleOrderAllowedCheck; 0x440696 FirstGeneratorNext; 0x422ff1 UnitIsOnCovertMission; 0x4463e1 SendUnitOrdersAndName |
| Called by | 0x450ccc ComputerTaskForceSuicideAction; 0x450d1b ComputerTaskForceAttackAndGhostsAction |
| Data | none |
| Tests | T3-0x450634-01 |

## What it does

For each filled slot 0 to 15 of a committed Attack or Suicide task force whose unit is not on a Transfer mission (13 to 19), sets the unit's battle order: Juggernaut with retreat 100 where 0x450353 allows it, else Berserk with retreat 100 where allowed and the slot is 4 or more, else Attack Units Only with retreat 50 + a first-generator draw mod 50 (50 to 99); a covert mission (1 to 6) is cleared to none, and the orders are sent (command 17, without the name).

## How it is used

Called by the Suicide task force's act step 0x450ccc once its countdown is below 0, before it strikes (0x4505c0), and by the Attack act step 0x450d1b when the task force is committed (+0x18 = 1). Draw order: one FirstGeneratorNext 0x440696 draw for each member given Attack Units Only, in slot order 0 to 15; its callees draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x450634-0x450638
ptr task_force = argument 1     # the Attack or Suicide task-force record ; 0x450639
i32 slot = 0                                                 ; 0x45063c
while slot < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4506f0-0x4506f3
    if sx16(i16[task_force + 0x24 + slot * 2]) > 0 (signed)     # member 16-bit value above 0: the slot holds a unit ; 0x45063e-0x450644
        ptr unit = u32[task_force + 0x44 + slot * 4]     # member unit, read again before each use ; 0x45064a
        # a member on a Transfer mission (13 to 19) is left as it is: no orders, no draw
        if sx8(i8[unit + 0x25]) < 13 (signed) or sx8(i8[unit + 0x25]) > 19 (signed)     # unit + 0x25 mission ; 0x45064e-0x450662
            if ComputerTaskForceAttackBattleOrderAllowedCheck 0x450353(unit, 2) != 0     # Juggernaut allowed ; 0x450668-0x450675
                u8[unit + 0x24] = 2     # battle order Juggernaut   ; 0x450677-0x45067b
                u8[unit + 0x26] = 100     # retreat %               ; 0x45067f-0x450687
            else
                if ComputerTaskForceAttackBattleOrderAllowedCheck 0x450353(unit, 1) != 0 and slot > 3 (signed)     # Berserk allowed, slots 4 to 15 only ; 0x450689-0x45069b
                    u8[unit + 0x24] = 1     # battle order Berserk  ; 0x45069d-0x4506a1
                    u8[unit + 0x26] = 100     # retreat %           ; 0x4506a5-0x4506ad
                else
                    u8[unit + 0x24] = 3     # battle order Attack Units Only ; 0x4506af-0x4506b3
                    u32 roll = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x4506b7
                    u8 retreat = trunc8(roll mod 50 + 50)     # unsigned division, remainder kept, then 8-bit add: 50 to 99 ; 0x4506bc-0x4506c5
                    u8[unit + 0x26] = retreat     # retreat %       ; 0x4506c8-0x4506cc
                end
            end
            if UnitIsOnCovertMission 0x422ff1(unit) != 0     # mission 1 to 6 ; 0x4506cf-0x4506da
                u8[unit + 0x25] = 0     # mission none              ; 0x4506dc-0x4506e0
            end
            SendUnitOrdersAndName 0x4463e1(unit, 0)     # orders only, not the name ; 0x4506e4-0x4506ea
        end
    end
    slot = slot + 1                                          ; 0x4506ef
end
frame pop esi; pop ebx; pop ebp; ret 4     # eax is left as the last call left it ; 0x4506f9-0x4506fc
```
