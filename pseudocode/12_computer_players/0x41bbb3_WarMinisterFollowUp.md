# 0x41bbb3 WarMinisterFollowUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41bbb3 |
| Name | WarMinisterFollowUp |
| Range | 0x41bbb3-0x41bc04 81 sha256:6d60211d807ce110d4bdfd1aed28c12e3bd4de4c3f0cc1e5996d67fc5db0dffd |
| System | 12 |
| File | 12_computer_players/0x41bbb3_WarMinisterFollowUp.md |
| Status | written |
| Build order | 30 |
| Tracker | 631 |
| Rules | F33.7; F33.10; F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); slot:ptr@[ebp+0xc] (the War minister's slot record, player record + 0x5a + 0x56 x position) |
| Returns | none (eax holds what the last call left; the phase runner 0x412eef does not read it) |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); 0x4ed50c:player records of 0x25e bytes (the address is used as a number: the player's own record) |
| Writes | 0x4b5f98:ptr War's current player record; 0x4b5f9c:ptr War's current minister slot (this slot); through callees: workers placed and colonists moved (0x4170ea), task-force memberships repaired (0x41cc48), units moved off over-full territories (0x41c995), task-force actions (0x41d000), idle Sea Transports and their cargo disbanded (0x41b903) |
| Random | none |
| Calls | 0x4170ea ComputerPlayerMinisterWorkersPlace; 0x41cc48 ComputerTaskForceMembershipsRepair; 0x41c995 WarMinisterStackLimitEnforce; 0x41d000 ComputerTaskForcesActionsRun; 0x41b903 WarMinisterIdleSeaTransportsDisband |
| Called by | ptr@0x470ba4 |
| Data | none |
| Tests |  |

## What it does

The War minister's follow-up step (spec F33.7, F33.10, F33.15): sets War's current player record and slot, staffs War's buildings for construction, culture, units and trade (bar mask 0x4884) allowing 25 credits for colonist moves (0x4170ea), then in this order repairs task-force memberships (0x41cc48), moves units over the stack limit (0x41c995), makes the task forces act (0x41d000) and disbands idle Sea Transports past the first three (0x41b903).

## How it is used

War's follow-up pointer in the minister table 0x470b88 (0x470ba4), called by the phase runner 0x412eef in phase 2 with (player, slot). It draws no random number itself; the only draws are those of the task-force actions in ComputerTaskForcesActionsRun 0x41d000 (first generator; phase by phase, task force 0 to 7 within each, as the files of 0x41d000 and 0x41ef29 say); 0x4170ea, 0x41cc48 and 0x41c995 before it and 0x41b903 after it draw nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                         ; 0x41bbb3-0x41bbb6
ptr slot = argument 2     # the War minister's slot record     ; 0x41bbb7
i32 player = argument 1                                        ; 0x41bbba
ptr player_record = 0x4ed50c + player * 0x25e     # player records of 0x25e bytes; product signed, lower 32 bits kept ; 0x41bbbd-0x41bbc3
u32[0x4b5f98] war_current_player_record = player_record        ; 0x41bbc9
u32[0x4b5f9c] war_current_minister_slot = slot                 ; 0x41bbcf
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, 0x4884, 25)     # colony's territory list ring; bar mask 0x4884 (construction, culture, units, trade); 25 credits for colonist moves ; 0x41bbd4-0x41bbe2
ComputerTaskForceMembershipsRepair 0x41cc48(player)            ; 0x41bbe7-0x41bbe8
WarMinisterStackLimitEnforce 0x41c995(player)                   ; 0x41bbed-0x41bbee
ComputerTaskForcesActionsRun 0x41d000(player)                  ; 0x41bbf3-0x41bbf4
WarMinisterIdleSeaTransportsDisband 0x41b903(player)           ; 0x41bbf9-0x41bbfa
frame pop ebx; pop ebp; ret 8     # eax holds what the last call left ; 0x41bbff-0x41bc01
```
