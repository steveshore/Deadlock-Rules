# 0x411420 SenatorBobMinisterWeightsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x411420 |
| Name | SenatorBobMinisterWeightsSet |
| Range | 0x411420-0x411459 57 sha256:1749025f1695a34fdd18bfef405b5f435fdb3d2c1e3cdb9038a3d3f63662d557 |
| System | 12 |
| File | 12_computer_players/0x411420_SenatorBobMinisterWeightsSet.md |
| Status | written |
| Build order | 1 |
| Tracker | 455 |
| Rules | F33.5 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x4ed518:i32 player records + 0xc credits (0x4ed50c + 0x25e x player); 0x4707e4:minister weight list for credits above 1,000 (the address is used as a number); 0x4707b4:Senator Bob's own minister weight list (the address is used as a number) |
| Writes | none (ComputerPlayerMinisterSlotsSet 0x412de5 writes the minister slots) |
| Random | none |
| Calls | 0x412de5 ComputerPlayerMinisterSlotsSet |
| Called by | 0x411652 SenatorBobTurn |
| Data | computer_players.json#tables.minister_weight_lists |
| Tests | T3-0x411420-01 |

## What it does

Sets Senator Bob's six minister weights for the turn (spec F33.5): the list 0x4707e4 (Defense 25, War 5, Government 25, Commerce 20, Technology 5, Labor 20) while the credits (player + 0xc, signed) are above 1,000, else his own list 0x4707b4 (20, 15, 10, 15, 20, 20), both without clearing the slots.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x411420-0x411421
i32 player = argument 1                                          ; 0x411423
if i32[0x4ed518 + player * 0x12f * 2] > 1000 (signed)     # player + 0xc credits (signed product, lower 32 bits kept) ; 0x411426-0x411437
    ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x4707e4, 0)     # rich list: Defense 25, War 5, Government 25, Commerce 20, Technology 5, Labor 20; then jumps to the end ; 0x411439-0x411446
else
    ComputerPlayerMinisterSlotsSet 0x412de5(player, 0x4707b4, 0)     # Senator Bob's own weight list (the one his setup uses) ; 0x411448-0x411450
end
frame pop ebp; ret 4                                             ; 0x411455-0x411456
```
