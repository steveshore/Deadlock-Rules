# 0x450ccc ComputerTaskForceSuicideAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450ccc |
| Name | ComputerTaskForceSuicideAction |
| Range | 0x450ccc-0x450d05 57 sha256:3212d21eed4d4134e2a4c0a11dd8c0f429eb3f66dbe3eb808e48b71eedab7937 |
| System | 12 |
| File | 12_computer_players/0x450ccc_ComputerTaskForceSuicideAction.md |
| Status | written |
| Build order | 27 |
| Tracker | 1792 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (a Suicide task-force record, kind 14, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index) |
| Returns | none (eax as the last call left it; the dispatcher 0x41ef29 does not use it) |
| Reads | task_force+0x14:i32 Suicide countdown |
| Writes | task_force+0x14:i32 Suicide countdown (lowered by 1 each call); task_force+0x10:ptr destination territory (set to the result of 0x4506ff on the 1-in-4 draw, 0 when there is none) |
| Random | first generator x1 @0x450cd9 |
| Calls | 0x440696 FirstGeneratorNext; 0x4506ff ComputerTaskForceAttackTargetChoose; 0x450634 ComputerTaskForceAttackCommittedBattleOrdersSet; 0x4505c0 ComputerTaskForceStrike |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | none |
| Tests | T3-0x450ccc-01 |

## What it does

The Suicide task force's phase-1 action (spec F33.15 .321353): it lowers its countdown + 0x14; while that is still 0 or more, a draw with its low 2 bits 0 (1 in 4) chooses the target again (0x4506ff) and stores it as the destination, without moving; once it is below 0 it sets battle orders (0x450634) and strikes with route flag 0 (0x4505c0).

## How it is used

Reached from the action step 0x41ef29 for kind 14 in phase 1 (phase 0 calls 0x450d05, which ends the task force once the countdown is below 0). Draw order: while the countdown is 0 or more, its own draw at 0x450cd9 (0x4506ff draws none); once below 0, the draws of 0x450634 (one per member that gets Attack Units Only, in slot order), then 0x4505c0, which draws none itself; the orders and moves themselves draw nothing; SendCommand 0x446945 draws nothing itself and returns at once outside a network game (0x44694f); in a network game, while the network library's test (pointer 0x574964) gives 0 for a computer player, it pumps messages and applies received commands (0x44696b, 0x446976), which draw as the file of the command receiver 0x44717a says.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx       ; 0x450ccc-0x450cd0
ptr task_force = argument 1                                  ; 0x450cd1
i32[task_force + 0x14] = i32[task_force + 0x14] - 1     # countdown ; 0x450cd4
if i32[task_force + 0x14] >= 0 (signed; js tests the sign of the result) ; 0x450cd7
    u32 draw = FirstGeneratorNext 0x440696()                 ; 0x450cd9
    if (draw & 3) == 0     # 1 in 4: choose the target again, without moving ; 0x450cde-0x450ce0
        # enemy_strength = local_0x4, filled by the callee but not read here
        ptr target = ComputerTaskForceAttackTargetChoose 0x4506ff(task_force, address of enemy_strength) ; 0x450ce2-0x450ce7
        u32[task_force + 0x10] = target     # destination, 0 when there is none; then jumps to the frame exit ; 0x450cec-0x450cef
    end
else
    ComputerTaskForceAttackCommittedBattleOrdersSet 0x450634(task_force) ; 0x450cf1-0x450cf2
    ComputerTaskForceStrike 0x4505c0(task_force, 0)     # route flag 0 ; 0x450cf7-0x450cfa
end
frame pop ebx; pop ecx; pop ebp; ret 4     # eax as the last call left it ; 0x450cff-0x450d02
```
