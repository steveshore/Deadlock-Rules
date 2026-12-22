# 0x42192d SpriteChangedAreaClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42192d |
| Name | SpriteChangedAreaClear |
| Range | 0x42192d-0x42194a 29 sha256:fb58684c067cad4b65053567de088038327ca81617c8f26e15c76c6381a56a5d |
| System | 14 |
| File | 14_graphics/0x42192d_SpriteChangedAreaClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 746 |
| Rules | UI U9.3 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | 0x4bce78:i32 changed area left (0); 0x4bce7c:i32 changed area top (0); 0x4bce80:i32 changed area right (0); 0x4bce84:i32 changed area bottom (0) |
| Random | none |
| Calls | none |
| Called by | 0x44ab03 SettlementViewAnimationTick; 0x452f95 BattleReplayFrameStep; 0x453013 BattleReplayRunToEndButton |
| Data | none |
| Tests |  |

## What it does

Empties the changed area 0x4bce78 by setting its left, top, right and bottom to 0, at the start of each animation frame before the sprites step and are drawn.

## Pseudocode

```
u32[0x4bce7c] = 0     # changed area top                         ; 0x42192d-0x42192f
u32[0x4bce84] = 0     # changed area bottom                      ; 0x421934-0x421936
u32[0x4bce78] = 0     # changed area left                        ; 0x42193b-0x42193d
u32[0x4bce80] = 0     # changed area right                       ; 0x421942-0x421944
frame ret                                                        ; 0x421949
```
