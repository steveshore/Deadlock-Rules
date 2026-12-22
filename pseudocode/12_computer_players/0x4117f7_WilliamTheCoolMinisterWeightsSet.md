# 0x4117f7 WilliamTheCoolMinisterWeightsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4117f7 |
| Name | WilliamTheCoolMinisterWeightsSet |
| Range | 0x4117f7-0x411849 82 sha256:2a085490e02709c719355b294e819070eb37ee17441826c7c60ed6f0e0dacf97 |
| System | 12 |
| File | 12_computer_players/0x4117f7_WilliamTheCoolMinisterWeightsSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 461 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x4ed518:i32 player records + 0xc credits (0x4ed50c + 0x25e x player); 0x4b5330:u32 enemy masks, one per player (0x4b5330 + 4 x player); 0x470910:minister weight list for credits above 1,000 (the address is used as a number); 0x4708e0:minister weight list at war (the address is used as a number); 0x4708b0:William the Cool's own minister weight list (the address is used as a number) |
| Writes | none (ComputerPlayerMinisterSlotsSet 0x412de5 writes the minister slots) |
| Random | none |
| Calls | 0x412de5 ComputerPlayerMinisterSlotsSet |
| Called by | 0x411957 WilliamTheCoolTurn |
| Data | computer_players.json#tables.minister_weight_lists |
| Tests | T3-0x4117f7-01 |

## What it does

Sets William the Cool's six minister weights for the turn (spec .360058): the list 0x470910 (Defense 25, War 0, Government 25, Commerce 25, Technology 5, Labor 20) while the credits (player + 0xc, signed) are above 1,000; else 0x4708e0 (20, 20, 0, 15, 15, 20) when his enemy mask is not 0; else his own list 0x4708b0 (20, 15, 5, 25, 15, 20); the slots are not cleared.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4117f7-0x4117f8
i32 player = argument 1                                          ; 0x4117fa
if i32[0x4ed518 + player * 0x12f * 2] > 1000 (signed)     # player + 0xc credits (signed product, lower 32 bits kept) ; 0x4117fd-0x41180e
    ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x470910, 0)     # rich list: Defense 25, War 0, Government 25, Commerce 25, Technology 5, Labor 20; then jumps to the end ; 0x411810-0x41181d
else if u32[0x4b5330 + player * 4] != 0     # enemy mask: at war with anyone ; 0x41181f-0x411827
    ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x4708e0, 0)     # war list: 20, 20, 0, 15, 15, 20; then jumps to the end ; 0x411829-0x411836
else
    ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x4708b0, 0)     # peace list, William the Cool's own (the one his setup uses): 20, 15, 5, 25, 15, 20 ; 0x411838-0x411840
end
frame pop ebp; ret 4                                             ; 0x411845-0x411846
```
