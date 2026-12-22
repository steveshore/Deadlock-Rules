# 0x446843 ReceiveLandingHomeTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446843 |
| Name | ReceiveLandingHomeTerritory |
| Range | 0x446843-0x44685c 25 sha256:6b5e2aef7818c051faf398e1cd3ab44acb0f77547b488aa8cb2e530b12b9c438 |
| System | 2 |
| File | 02_turn_flow/0x446843_ReceiveLandingHomeTerritory.md |
| Status | written |
| Build order | 11 |
| Tracker | 1556;135 |
| Rules | T4 + F29.1 |
| Arguments | stdcall ret 4; capsule:ptr@[ebp+8] (the received command 46 capsule: 16-bit value +0x10 player, 16-bit value +0x12 territory) |
| Returns | none |
| Reads | capsule+0x10:u16 player number; capsule+0x12:u16 territory number |
| Writes | none |
| Random | none |
| Calls | 0x45ccc4 LandingHomeTerritoryApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receiver of network command 46: applies another player's landing pick with LandingHomeTerritoryApply 0x45ccc4(player, territory), taking both from the capsule's 16-bit values +0x10 and +0x12.

## How it is used

Reached from the command dispatcher 0x44717a; the sender is 0x44681e (SendLandingHomeTerritory).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x446843-0x446844
ptr capsule = argument 1     # the received network capsule of command 46 ; 0x446846
u32 player = zx16(u16[capsule + 0x10])                           ; 0x446849
u32 territory = zx16(u16[capsule + 0x12])                        ; 0x44684d
LandingHomeTerritoryApply 0x45ccc4(player, territory)            ; 0x446851-0x446853
frame pop ebp; ret 4                                             ; 0x446858-0x446859
```
