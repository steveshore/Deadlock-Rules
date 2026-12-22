# 0x419f75 TechnologyMinisterFollowUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419f75 |
| Name | TechnologyMinisterFollowUp |
| Range | 0x419f75-0x419fb5 64 sha256:b060eb447cd2691ea1011d728f912308004b71b2048996e321e74ba52bc9d142 |
| System | 12 |
| File | 12_computer_players/0x419f75_TechnologyMinisterFollowUp.md |
| Status | written |
| Build order | 26 |
| Tracker | 614 |
| Rules | F33.14 + F33.7 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); slot:ptr@[ebp+0xc] (the Technology minister's slot, player record + 0x5a + 0x56 x position) |
| Returns | none (eax is left as 0x4170ea left it) |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number); 0x4b58e4:u32 Technology's worker bar mask (written by the orders 0x419eb9); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number) |
| Writes | 0x4b58e8:ptr the Technology minister's current player record; 0x4b58ec:ptr the Technology minister's current minister slot (this slot); through 0x4170ea: workers placed, colonist moves and the slot's credits grant |
| Random | none |
| Calls | 0x4170ea ComputerPlayerMinisterWorkersPlace |
| Called by | ptr@0x470bd4 |
| Data | none |
| Tests |  |

## What it does

The Technology minister's follow-up step (spec F33.14): it records the player record and slot, then places its workers (0x4170ea) on the bars of the mask the orders step left, without upgrade (bit 17 cleared), with 25 credits for moving colonists.

## How it is used

Reached through the minister table 0x470b88 (Technology, + 0x4c entry, follow-up routine at 0x470bd4), which ComputerPlayerMinisterSlotsSet 0x412de5 copies into the minister's slot (+ 0xa); ComputerPlayerMinistersPhaseRun 0x412eef calls it in phase 2 of the personality's turn (after the worker share-out 0x416fcd, before the last staffing 0x416b34).

## Pseudocode

```
frame push ebp; mov ebp, esp                                                     ; 0x419f75-0x419f76
ptr slot = argument 2     # the Technology minister's slot in the player record (edx) ; 0x419f78
i32 player = argument 1     # player number 0 to 6 (eax)                          ; 0x419f7b
u32[0x4b58e8] = 0x4ed50c + player * 0x25e     # the Technology minister's current player record; signed product, lower 32 bits kept ; 0x419f7e-0x419f8a
u32[0x4b58ec] = slot     # the Technology minister's current minister slot        ; 0x419f90
u32 bar_mask = u32[0x4b58e4] & 0xfffdffff     # Technology's worker bar mask as the orders step left it, without upgrade (bit 17) ; 0x419f98-0x419f9e
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, bar_mask, 25)     # pushed from last to first; 0x4b4d60 the colony's territory list ring, first entry; 25 credits for moving colonists ; 0x419f96, 0x419fa4-0x419fac
frame pop ebp; ret 8                                                             ; 0x419fb1-0x419fb2
```
