# 0x417fd8 DefenseMinisterDefensePlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x417fd8 |
| Name | DefenseMinisterDefensePlace |
| Range | 0x417fd8-0x41800c 52 sha256:8f1c0d7e23e7b976260f8e165d49aa17d13a896c511b597b1531fde4c86508f2 |
| System | 12 |
| File | 12_computer_players/0x417fd8_DefenseMinisterDefensePlace.md |
| Status | written |
| Build order | 25 |
| Tracker | 574 |
| Rules | F33.9 + F33.8 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Defense minister's slot record, passed on) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4ed50c:player records, 0x25e bytes each (the address is used as a number: player record = 0x4ed50c + player x 0x25e) |
| Writes | none (through callees: 0x4b5754 by 0x417efa, demolitions by 0x417c5c, the new building and the budget by 0x41372f) |
| Random | none |
| Calls | 0x417efa DefenseMinisterWantedBuildingType; 0x417c5c DefenseMinisterTerritoryChoose; 0x41372f ComputerPlayerMinisterBuildingPlace |
| Called by | 0x41800c DefenseMinisterOrders |
| Data | none |
| Tests |  |

## What it does

The Defense minister's placing step: sets the wanted defense type again (0x417efa), chooses the territory again (0x417c5c) and, when one needs a defense, places the wanted building there alone with purpose 1 (0x41372f, a purpose that is no resource). What is placed is the type in the slot (+0x44, read at 0x413740), which the score step 0x417f4b wrote, not the type set anew here; when it is 0, nothing is placed.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x417fd8-0x417fdb
i32 player = argument 1     # player number ; 0x417fdc
DefenseMinisterWantedBuildingType 0x417efa(player)     # sets u32[0x4b5754] ; 0x417fdf-0x417fe0
ptr territory = DefenseMinisterTerritoryChoose 0x417c5c(player)     # the territory that needs a defense most, or 0; this call can also demolish ; 0x417fe5-0x417fe6
if territory != 0 ; 0x417feb-0x417fed
    ComputerPlayerMinisterBuildingPlace 0x41372f(0x4ed50c + player * 0x25e, argument 2, territory, 1)     # player record (0x4ed50c player records of 0x25e bytes, signed product, lower 32 bits kept), the Defense slot, only that territory, purpose 1 (no resource) ; 0x417fef-0x418002
end
frame pop ebx; pop ebp; ret 8 ; 0x418007-0x418009
```
