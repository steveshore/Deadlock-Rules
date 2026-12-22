# 0x41881c CommerceMinisterFollowUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41881c |
| Name | CommerceMinisterFollowUp |
| Range | 0x41881c-0x41885c 64 sha256:4c2c0a1371e1d25c164e041cbd3dfc489e2950f663944327ea2c2122fb8e78ac |
| System | 12 |
| File | 12_computer_players/0x41881c_CommerceMinisterFollowUp.md |
| Status | written |
| Build order | 26 |
| Tracker | 584 |
| Rules | F33.12 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Commerce minister's slot record, player record + 0x5a + 0x56 x 3) |
| Returns | none (eax holds what the call left; the phase runner 0x412eef does not read it) |
| Reads | 0x4b5770:u32 Commerce staffing bar mask (left by the orders step 0x41875c); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); 0x4ed50c:player records of 0x25e bytes (the address is used as a number: the colony's own player record) |
| Writes | 0x4b5868:ptr current player record; 0x4b586c:ptr current minister slot (this slot); neither is read before the routine returns; through callees: workers placed and colonists moved (0x4170ea) |
| Random | none |
| Calls | 0x4170ea ComputerPlayerMinisterWorkersPlace |
| Called by | ptr@0x470bc4 |
| Data | none |
| Tests |  |

## What it does

The Commerce minister's follow-up step (spec F33.12): sets the current player and slot globals again and staffs its buildings with the mask its orders step left in 0x4b5770, upgrade bars (bit 17) taken out, allowing 25 credits for colonist moves (0x4170ea).

## How it is used

Commerce's follow-up pointer in the minister table 0x470b88 (0x470bc4), called by the phase runner 0x412eef in phase 2 with (player, slot), after the orders step 0x41875c has set the mask for the same player.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x41881c-0x41881d
ptr slot = argument 2     # the Commerce minister's slot record  ; 0x41881f
i32 player = argument 1                                          ; 0x418822
u32[0x4b5868] current_player_record = 0x4ed50c + player * 0x25e     # player records of 0x25e bytes; nothing below reads it ; 0x418825-0x418831
u32[0x4b586c] current_minister_slot = slot     # nothing below reads it ; 0x418837
u32 bar_mask = u32[0x4b5770] & 0xfffdffff     # the mask the orders step 0x41875c left, without bit 17 (upgrade) ; 0x41883f-0x418845
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, bar_mask, 25)     # colony's territory list ring; 25 credits for colonist moves ; 0x41883d, 0x41884b-0x418853
frame pop ebp; ret 8     # eax holds what the call left          ; 0x418858-0x418859
```
