# 0x450d1b ComputerTaskForceAttackAndGhostsAction
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x450d1b |
| Name | ComputerTaskForceAttackAndGhostsAction |
| Range | 0x450d1b-0x450f4b 560 sha256:65cbe5e1b1e797bdd1ae8a131e506a839205513b1c70dbd93432582fe3cc2436 |
| System | 12 |
| File | 12_computer_players/0x450d1b_ComputerTaskForceAttackAndGhostsAction.md |
| Status | written |
| Build order | 27 |
| Tracker | 1794 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; task_force:ptr@[ebp+8] (an Attack (kind 3) or Ghosts (kind 9) task-force record, 0x84 bytes) |
| Returns | none (eax as the last call left it; the dispatcher 0x41ef29 does not use it) |
| Reads | task_force+0x0:u32 kind (9 Ghosts gives route flag 0, any other 1); task_force+0xa:i16 player; task_force+0x8:i16 enemy player; task_force+0x10:ptr destination territory; task_force+0x18:u32 counter (1 committed by a strike); task_force+0x20:u32 split countdown (wait turns); territory+0x5f6:i16 defenses the player sees in the target territory; 0x4b4ce8:u32 colony summary + 0, territories counted (0x78-byte summary filled by 0x43f4b5 for the player whose turn it is) |
| Writes | task_force+0x18:u32 counter (set to 0); task_force+0x10:ptr destination territory (set to the target, or to 0 then to the target) |
| Random | first generator x1 @0x450f0a |
| Calls | 0x4501a1 ComputerTaskForceAttackGroundMembersOnOtherContinentsRemove; 0x41e2a8 ComputerTaskForceEnemyChooseAgain; 0x450af4 ComputerTaskForceAttackMembersOrdersSetAndCount; 0x41d281 ComputerTaskForceStrengthWithoutShips; 0x4506ff ComputerTaskForceAttackTargetChoose; 0x450583 ComputerTaskForceAttackMemberOnTransferCheck; 0x41c4b0 ComputerTaskForceMembersMove; 0x4505c0 ComputerTaskForceStrike; 0x4500ff ComputerTaskForceSoftenForTerritoryRequest; 0x44ffac ComputerTaskForceAttackMoreUnitsRequest; 0x41cf43 ComputerTaskForceEnd; 0x450634 ComputerTaskForceAttackCommittedBattleOrdersSet; 0x450b7e ComputerTaskForceAttackSplitIntoSuicide; 0x440696 FirstGeneratorNext; 0x450a29 ComputerTaskForceAttackFallbackDestinationSet |
| Called by | 0x41ef29 ComputerTaskForceActionStep |
| Data | none |
| Tests | T3-0x450d1b-01 |

## What it does

The phase-1 action of an Attack or Ghosts task force (spec F33.15 .324972): it drops ground members on other continents, re-chooses the enemy if needed, readies the members and counts its slots n, takes its strength S and wanted strength W (0x41d281) and the target and its strength E (0x4506ff); a member on Transfer only moves (route flag 0), no target sets the fallback destination (0x450a29); else S > E strikes, S + W < E asks for more units (after a first ask that adds one, once more whatever S + W then is, then again while short) or a Soften task force, and a seen defense asks for a Soften task force. Then a committed task force sets battle orders; else, with n of 8 or more (6 with a one-territory colony, 4 once the split countdown runs), it may split into two Suicide task forces (0x450b7e), and otherwise it strikes on a 20% draw (draw mod 100 below 20, unsigned) when S >= E / 2 (sar) or S >= E / 3 (idiv) with n of 8 or more, and moves otherwise.

## How it is used

Reached from the action step 0x41ef29 for kinds 3 and 9 in phase 1. Draw order: first the draws of 0x41e2a8 (through 0x4140a9 at 0x4140d5, then its loops at 0x4141c4 and 0x414296, only when the enemy is chosen again); then in the tail either the draws of 0x450634 (committed: one per member that gets Attack Units Only) or the draw of 0x450b7e at 0x450b90 (when the count tests hold and its countdown is 0), then its own draw at 0x450f0a when the strike roll is reached; the orders and moves themselves (0x4463e1, 0x412293) draw nothing; SendCommand 0x446945 draws nothing itself and returns at once outside a network game (0x44694f); in a network game, while the network library's test (pointer 0x574964) gives 0 for a computer player, it pumps messages and applies received commands (0x44696b, 0x446976), which draw as the file of the command receiver 0x44717a says (SendCommandWithText 0x4469f6 the same way, 0x446a2b, 0x446a36).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x18; push ebx; push esi; push edi ; 0x450d1b-0x450d23
ptr task_force = argument 1                                  ; 0x450d24
i32 player = sx16(i16[task_force + 0xa])     # local_0x14    ; 0x450d27-0x450d2b
i32 route_flag = 0                                           ; 0x450d2e
if u32[task_force + 0x0] != 9, route_flag = route_flag + 1     # kind: 1 for Attack (3), 0 for Ghosts (9) ; 0x450d30-0x450d35
u32[task_force + 0x18] = 0     # counter: not committed      ; 0x450d36-0x450d38
ComputerTaskForceAttackGroundMembersOnOtherContinentsRemove 0x4501a1(task_force) ; 0x450d3b-0x450d3c
ComputerTaskForceEnemyChooseAgain 0x41e2a8(task_force)     # draws through 0x4140a9 when the enemy is chosen again ; 0x450d41-0x450d42
i32 slot_count = ComputerTaskForceAttackMembersOrdersSetAndCount 0x450af4(task_force)     # n, local_0x10 ; 0x450d47-0x450d4d
# wanted_strength = local_0x8 (W), enemy_strength = local_0xc (E), target = local_0x4
i32 own_strength = ComputerTaskForceStrengthWithoutShips 0x41d281(task_force, address of wanted_strength)     # S ; 0x450d50-0x450d5a
ptr target = ComputerTaskForceAttackTargetChoose 0x4506ff(task_force, address of enemy_strength) ; 0x450d5c-0x450d66
if ComputerTaskForceAttackMemberOnTransferCheck 0x450583(task_force) != 0 ; 0x450d69-0x450d71
    u32[task_force + 0x10] = target     # destination        ; 0x450d73-0x450d76
    ComputerTaskForceMembersMove 0x41c4b0(task_force, 0, 0)     # route flag 0 even for Attack; every member; then jumps to the frame exit ; 0x450d79-0x450d83
else if target == 0 ; 0x450d88-0x450d8c
    ComputerTaskForceAttackFallbackDestinationSet 0x450a29(task_force)     # code placed just before the frame exit ; 0x450f3c-0x450f3d
else
    u32[task_force + 0x10] = 0                               ; 0x450d92-0x450d94
    if own_strength > enemy_strength (signed) ; 0x450d97-0x450d9a
        u32[task_force + 0x10] = target                      ; 0x450d9c-0x450d9f
        ComputerTaskForceStrike 0x4505c0(task_force, route_flag) ; 0x450da2-0x450da9
    else if wanted_strength + own_strength < enemy_strength (signed) ; 0x450dae-0x450db6
        u32[task_force + 0x10] = target                      ; 0x450dbc-0x450dbf
        if u32[task_force + 0x10] != 0 and i16[u32[task_force + 0x10] + 0x5f6] > 0 (signed)     # defenses the player sees there; the first test always holds ; 0x450dc2-0x450dd3
            ComputerTaskForceSoftenForTerritoryRequest 0x4500ff(sx16(i16[task_force + 0xa]), sx16(i16[task_force + 0x8]), u32[task_force + 0x10])     # player; enemy; territory; result not used ; 0x450dd5-0x450de2
        end
        i32 added = ComputerTaskForceAttackMoreUnitsRequest 0x44ffac(task_force, enemy_strength - (wanted_strength + own_strength)) ; 0x450de7-0x450df3
        if added != 0 ; 0x450df8-0x450dfa
            own_strength = ComputerTaskForceStrengthWithoutShips 0x41d281(task_force, address of wanted_strength) ; 0x450dfc-0x450e06
            while wanted_strength + own_strength < enemy_strength (signed)     # tested at the end of each pass; the first pass always runs ; 0x450e2c-0x450e34
                slot_count = slot_count + 1                  ; 0x450e08
                added = ComputerTaskForceAttackMoreUnitsRequest 0x44ffac(task_force, enemy_strength - (wanted_strength + own_strength)) ; 0x450e0b-0x450e17
                if added == 0, go to move_after_asking     # leaves the loop ; 0x450e1c-0x450e1e
                own_strength = ComputerTaskForceStrengthWithoutShips 0x41d281(task_force, address of wanted_strength) ; 0x450e20-0x450e2a
            end
            move_after_asking: ComputerTaskForceMembersMove 0x41c4b0(task_force, route_flag, 0) ; 0x450e36-0x450e3f
        else if wanted_strength == 0 ; 0x450e41-0x450e45
            ptr softener = ComputerTaskForceSoftenForTerritoryRequest 0x4500ff(player, sx16(i16[task_force + 0x8]), target)     # no defense test; local_0x18 ; 0x450e47-0x450e57
            if softener != 0     # a Soften or Pummel task force with that destination and its + 0x1c set ; 0x450e5a-0x450e5c
                ComputerTaskForceEnd 0x41cf43(softener)      ; 0x450e5e-0x450e61
                ComputerTaskForceStrike 0x4505c0(task_force, route_flag) ; 0x450e66-0x450e6d
            else
                ComputerTaskForceMembersMove 0x41c4b0(task_force, route_flag, 0) ; 0x450e6f-0x450e78
            end
        else
            ComputerTaskForceMembersMove 0x41c4b0(task_force, route_flag, 0) ; 0x450e7a-0x450e83
        end
    else
        # S <= E <= S + W: no move this step, only the tail below
        u32[task_force + 0x10] = target                      ; 0x450e85-0x450e88
        if u32[task_force + 0x10] != 0 and i16[u32[task_force + 0x10] + 0x5f6] > 0 (signed)     # the first test always holds ; 0x450e8b-0x450e9c
            ComputerTaskForceSoftenForTerritoryRequest 0x4500ff(sx16(i16[task_force + 0xa]), sx16(i16[task_force + 0x8]), u32[task_force + 0x10])     # result not used ; 0x450e9e-0x450eab
        end
    end
    if u32[task_force + 0x18] == 1     # committed by a strike ; 0x450eb0-0x450eb4
        ComputerTaskForceAttackCommittedBattleOrdersSet 0x450634(task_force)     # then jumps to the frame exit ; 0x450eb6-0x450ebc
    else if (slot_count >= 8 or (slot_count >= 6 and u32[0x4b4ce8] == 1) or (slot_count >= 4 and u32[task_force + 0x20] != 0)) and ComputerTaskForceAttackSplitIntoSuicide 0x450b7e(task_force) != 0     # all signed; 0x4b4ce8 colony summary + 0 territories counted; + 0x20 split countdown; the split is called only when a count test holds ; 0x450ec1-0x450eea
        # it split: nothing more this turn
    else if own_strength >= (enemy_strength >> 1) (signed; sar rounds toward minus infinity) or (own_strength >= enemy_strength / 3 (signed idiv, quotient kept, rounds toward zero) and slot_count >= 8) ; 0x450eec-0x450f08
        u32 draw = FirstGeneratorNext 0x440696()             ; 0x450f0a
        if draw % 100 < 20 (unsigned div, remainder kept)     # 20% strike roll ; 0x450f0f-0x450f1b
            ComputerTaskForceStrike 0x4505c0(task_force, route_flag) ; 0x450f1d-0x450f24
        else
            ComputerTaskForceMembersMove 0x41c4b0(task_force, route_flag, 0) ; 0x450f26-0x450f2f
        end
    else
        ComputerTaskForceMembersMove 0x41c4b0(task_force, route_flag, 0) ; 0x450f31-0x450f3a
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4     # eax as the last call left it ; 0x450f42-0x450f48
```
