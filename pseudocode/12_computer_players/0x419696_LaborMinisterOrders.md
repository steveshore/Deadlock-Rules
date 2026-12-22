# 0x419696 LaborMinisterOrders
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419696 |
| Name | LaborMinisterOrders |
| Range | 0x419696-0x41970e 120 sha256:159a96c477f1299c5db2979c9c40c30ab42740ff0011d53a5510ef244130aa53 |
| System | 12 |
| File | 12_computer_players/0x419696_LaborMinisterOrders.md |
| Status | written |
| Build order | 26 |
| Tracker | 601 |
| Rules | F33.13 + F33.1 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); slot:ptr@[ebp+0xc] (the Labor minister's slot, player record + 0x5a + 0x56 x position) |
| Returns | none (eax is left as the last callee left it) |
| Reads | 0x4ed50c:player records, 0x25e bytes each, slots 0 to 6 (the address is used as a number); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b8726:u16 race table row 21 riot threshold (working table 0x4b8600 + 14 x 21, 16-bit value per race); 0x4b4d60:the colony's territory list ring, first entry (the address is passed as a number); 0x476a0c:u32 Labor's research wish list (technology numbers ended by a 0; the address is passed as a number) |
| Writes | 0x4b5870:ptr Labor's current player record; 0x4b5874:ptr Labor's current minister slot (this slot); 0x4b5878:i32 Labor's food need (the colony's colonists / 100 summed per territory; 0 for a race whose riot threshold is 0); through callees: the research wish (0x419ae0), slot + 0x44 wanted building type and new buildings (0x418e72), workers and colonist moves (0x418f43) |
| Random | none |
| Calls | 0x418a68 LaborMinisterFoodNeedOfColony; 0x419ae0 ComputerPlayerResearchWishFromList; 0x418e72 LaborMinisterWantedBuildingsPlace; 0x418f43 LaborMinisterBuildingsStaff |
| Called by | ptr@0x470be0 |
| Data | races.csv; computer_players.json#tables.minister_wish_lists |
| Tests |  |

## What it does

The Labor minister's orders step (spec F33.13): it records the player record and slot for its callees, works out the food need (0 for a race whose riot threshold is 0, Cyth), then names Labor's research wish from its list, places its wanted buildings (0x418e72) and staffs its buildings (0x418f43), in that order.

## How it is used

Reached through the minister table 0x470b88 (Labor, + 0x58 entry, orders routine at 0x470be0), which ComputerPlayerMinisterSlotsSet 0x412de5 copies into the minister's slot (+ 0x6); ComputerPlayerMinistersPhaseRun 0x412eef calls it in phase 1 of the personality's turn (after the budget allocator, before the worker share-out 0x416fcd).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                                  ; 0x419696-0x41969a
ptr slot = argument 2     # the Labor minister's slot in the player record (esi)  ; 0x41969b
i32 player = argument 1     # player number 0 to 6 (ebx)                          ; 0x41969e
u32[0x4b5870] = 0x4ed50c + player * 0x25e     # Labor's current player record; signed product, lower 32 bits kept ; 0x4196a1-0x4196ad
u32[0x4b5874] = slot     # Labor's current minister slot                          ; 0x4196b2
u32[0x4b5878] = LaborMinisterFoodNeedOfColony 0x418a68(player, 0x4b4d60)     # Labor's food need; 0x4b4d60 the colony's territory list ring, first entry ; 0x4196b8-0x4196c3
i32 race = sx8(i8[0x4ed50e + player * 0x25e])     # player record + 2 race (index player * 0x12f, times 2) ; 0x4196c8-0x4196ce
if u16[0x4b8726 + race * 2] == 0     # race table row 21 riot threshold is 0 (Cyth) ; 0x4196d6-0x4196df
    u32[0x4b5878] = 0     # no food need                                           ; 0x4196e1-0x4196e3
ComputerPlayerResearchWishFromList 0x419ae0(player, 5, 0x476a0c)     # minister 5 Labor, Labor's wish list ; 0x4196e8-0x4196f0
LaborMinisterWantedBuildingsPlace 0x418e72(player, slot)                         ; 0x4196f5-0x4196f7
LaborMinisterBuildingsStaff 0x418f43(player, slot, 0x4b4d60)     # 0x4b4d60 the colony's territory list ring, first entry ; 0x4196fc-0x419703
frame pop esi; pop ebx; pop ebp; ret 8                                           ; 0x419708-0x41970b
```
