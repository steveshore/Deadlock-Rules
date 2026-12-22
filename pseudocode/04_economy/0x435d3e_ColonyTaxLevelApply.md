# 0x435d3e ColonyTaxLevelApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435d3e |
| Name | ColonyTaxLevelApply |
| Range | 0x435d3e-0x435d61 35 sha256:d7820c9dc90d801b94530eed57c9ac93c00bfe0030f3e597a567c05fc92a2b44 |
| System | 4 |
| File | 04_economy/0x435d3e_ColonyTaxLevelApply.md |
| Status | written |
| Build order | 20 |
| Tracker | 1144 |
| Rules | P10 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); level:u8@[ebp+0xc] (colony-wide tax level 0 to 5, not checked) |
| Returns | none (eax is left as 0x44c27b left it) |
| Reads | 0x47fa78:ptr local player record |
| Writes | 0x4ed517:u8 player records + 0xb colony-wide tax level (0x25e-byte records from 0x4ed50c, indexed by player) |
| Random | none |
| Calls | 0x44c27b ToolbarReadoutsRefresh |
| Called by | 0x445e6d ReceiveColonyTaxLevel; 0x445e95 SendColonyTaxLevel |
| Data | none |
| Tests | T3-0x435d3e-01 |

## What it does

Sets the colony-wide tax level of a player (spec P10, player record + 0xb) to the low byte of the level given, with no range check, then refreshes the status panel for the local player's record (0x44c27b).

## How it is used

Called by the command 33 receiver 0x445e6d and by the sender 0x445e95, which first sends command 33 (0x446945) and then sets the level on its own machine.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x435d3e-0x435d3f
u8 level = trunc8(argument 2)                                    ; 0x435d41
u8[0x4ed517 + argument 1 * 0x25e] = level     # player records + 0xb colony tax level ; 0x435d44-0x435d4b
ToolbarReadoutsRefresh 0x44c27b(ptr[0x47fa78])     # refresh the status panel for the local player's record ; 0x435d52-0x435d58
frame pop ebp; ret 8                                             ; 0x435d5d-0x435d5e
```
