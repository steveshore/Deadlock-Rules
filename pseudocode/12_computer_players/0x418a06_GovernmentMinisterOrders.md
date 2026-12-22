# 0x418a06 GovernmentMinisterOrders
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418a06 |
| Name | GovernmentMinisterOrders |
| Range | 0x418a06-0x418a41 59 sha256:6c5467786eb2c3b961b08ae7fe0f894359736252d54e15ff38cd2c829b35cbf3 |
| System | 12 |
| File | 12_computer_players/0x418a06_GovernmentMinisterOrders.md |
| Status | written |
| Build order | 26 |
| Tracker | 589 |
| Rules | F33.11 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Government minister's slot record, player record + 0x5a + 0x56 x 2) |
| Returns | none (eax holds what the last call left; the phase runner 0x412eef does not read it) |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number: player record = 0x4ed50c + player x 0x25e); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number) |
| Writes | none (through callees: the new building, the budget or an Expand task force (0x41372f), workers placed (0x4170ea)) |
| Random | none |
| Calls | 0x41372f ComputerPlayerMinisterBuildingPlace; 0x4170ea ComputerPlayerMinisterWorkersPlace |
| Called by | ptr@0x470bb0 |
| Data | none |
| Tests |  |

## What it does

The Government minister's orders step (spec F33.11): places its wanted building (Shipyard or City Center, chosen by its score step) in any territory of the colony with purpose 14, which is no resource purpose, so a poor site asks for an Expand task force for housing (0x41372f, result not used); then staffs its construction and trade bars with no credits (0x4170ea, mask 0x4004).

## How it is used

Government's orders pointer in the minister table 0x470b88 (0x470bb0), called by the phase runner 0x412eef in phase 1 with (player, slot).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x418a06-0x418a0a
ptr slot = argument 2     # the Government minister's slot record ; 0x418a0b
i32 player = argument 1                                          ; 0x418a0e
ComputerPlayerMinisterBuildingPlace 0x41372f(0x4ed50c + player * 0x25e, slot, 0, 14)     # player record; any territory of the colony's list; purpose 14 (the trade bar code), no resource purpose; result not used ; 0x418a11-0x418a23
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, 0x4004, 0)     # colony's territory list ring; construction (2) and trade (14) bars; no credits ; 0x418a28-0x418a36
frame pop esi; pop ebx; pop ebp; ret 8     # eax holds what the last call left ; 0x418a3b-0x418a3e
```
