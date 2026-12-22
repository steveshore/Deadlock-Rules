# 0x41800c DefenseMinisterOrders
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41800c |
| Name | DefenseMinisterOrders |
| Range | 0x41800c-0x41804c 64 sha256:fb4c2b7fd0d221a72ff5f5f29843f84dad46c66c72e3c21499f1a9e68241af45 |
| System | 12 |
| File | 12_computer_players/0x41800c_DefenseMinisterOrders.md |
| Status | written |
| Build order | 26 |
| Tracker | 575 |
| Rules | F33.9 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Defense minister's slot record, player record + 0x5a + 0x56 x 0) |
| Returns | none (eax holds what the last call left; the phase runner 0x412eef does not read it) |
| Reads | 0x4768f4:i32 the Defense minister's technology wish list (the address is passed to 0x419ae0); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number) |
| Writes | 0x4b5718:u32 building counts by family, 15 x 32-bit (the address is passed to 0x413a44, which fills it); through callees: the research wish (0x419ae0), the wanted defense type, demolitions and the new building (0x417fd8), workers placed (0x4170ea) |
| Random | none |
| Calls | 0x419ae0 ComputerPlayerResearchWishFromList; 0x413a44 ComputerPlayerBuildingCountsByFamily; 0x417fd8 DefenseMinisterDefensePlace; 0x4170ea ComputerPlayerMinisterWorkersPlace |
| Called by | ptr@0x470b90 |
| Data | computer_players.json#tables.minister_wish_lists |
| Tests |  |

## What it does

The Defense minister's orders step (spec F33.9): sets its research wish from its list 0x4768f4, counts the player's buildings by family into 0x4b5718, places a defense where one is needed (0x417fd8), then staffs its buildings' construction bars with no credits for colonist moves (0x4170ea, mask 4).

## How it is used

Entry 0 of the minister table 0x470b88 (orders pointer at 0x470b90), called by the phase runner 0x412eef in phase 1 with (player, slot).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x41800c-0x418010
ptr slot = argument 2     # the Defense minister's slot record   ; 0x418011
i32 player = argument 1                                          ; 0x418014
ComputerPlayerResearchWishFromList 0x419ae0(player, 0, 0x4768f4)     # minister 0 Defense, its technology wish list ; 0x418017-0x41801f
ComputerPlayerBuildingCountsByFamily 0x413a44(player, 0x4b5718)     # fills the 15 family counts 0x4b5718 ; 0x418024-0x41802a
DefenseMinisterDefensePlace 0x417fd8(player, slot)               ; 0x41802f-0x418031
ComputerPlayerMinisterWorkersPlace 0x4170ea(player, slot, 0x4b4d60, 4, 0)     # colony's territory list ring; bar mask 4: construction only; no credits ; 0x418036-0x418041
frame pop esi; pop ebx; pop ebp; ret 8     # eax holds what the last call left ; 0x418046-0x418049
```
