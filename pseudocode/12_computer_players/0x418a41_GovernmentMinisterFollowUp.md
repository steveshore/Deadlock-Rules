# 0x418a41 GovernmentMinisterFollowUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418a41 |
| Name | GovernmentMinisterFollowUp |
| Range | 0x418a41-0x418a68 39 sha256:649317791f04db5e34e642def5ac0fc86b1579b5ec3744264964a6f5e6f56b9c |
| System | 12 |
| File | 12_computer_players/0x418a41_GovernmentMinisterFollowUp.md |
| Status | written |
| Build order | 26 |
| Tracker | 590 |
| Rules | F33.11 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Government minister's slot record, player record + 0x5a + 0x56 x 2) |
| Returns | none (eax holds what the call left; the phase runner 0x412eef does not read it) |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number) |
| Writes | none (through callees: workers placed and colonists moved (0x4170ea)) |
| Random | none |
| Calls | 0x41885d GovernmentMinisterBarSharesWorkOutUnused; 0x4170ea ComputerPlayerMinisterWorkersPlace |
| Called by | ptr@0x470bb4 |
| Data | none |
| Tests |  |

## What it does

The Government minister's follow-up step (spec F33.11): calls 0x41885d, which works out bar shares and keeps none (no effect), then staffs its construction and trade bars again (mask 0x4004), allowing 25 credits for colonist moves (0x4170ea).

## How it is used

Government's follow-up pointer in the minister table 0x470b88 (0x470bb4), called by the phase runner 0x412eef in phase 2 with (player, slot).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x418a41-0x418a44
i32 player = argument 1                                          ; 0x418a45
GovernmentMinisterBarSharesWorkOutUnused 0x41885d(player)     # works out bar shares and keeps none: no effect ; 0x418a48-0x418a49
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, ptr argument 2, 0x4b4d60, 0x4004, 25)     # the Government minister's slot; colony's territory list ring; construction (2) and trade (14) bars; 25 credits for colonist moves ; 0x418a4e-0x418a5e
frame pop ebx; pop ebp; ret 8     # eax holds what the call left ; 0x418a63-0x418a65
```
