# 0x421a15 SpriteDrawnListCountClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421a15 |
| Name | SpriteDrawnListCountClear |
| Range | 0x421a15-0x421a1d 8 sha256:9b9d8ced57753facf93b09367b4eebb790157d7f0726f2de9b9053e4a2e7cb4f |
| System | 14 |
| File | 14_graphics/0x421a15_SpriteDrawnListCountClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 750 |
| Rules | UI U9.3 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | 0x477890:i32 drawn_sprite_count, the number of entries in the drawn-sprite list 0x4bf414 (0) |
| Random | none |
| Calls | none |
| Called by | 0x44ab03 SettlementViewAnimationTick; 0x452f95 BattleReplayFrameStep; 0x453013 BattleReplayRunToEndButton |
| Data | none |
| Tests |  |

## What it does

Sets the count 0x477890 of the drawn-sprite list 0x4bf414 to 0, so the next drawing pass lists its sprites from entry 0.

## How it is used

Called on each animation frame of the settlement view and the battle replay, before the view's drawing passes; 0x4216fb (empty the sprite list) also sets 0x477890 to 0.

## Pseudocode

```
u32[0x477890] = 0     # drawn_sprite_count: the list 0x4bf414 starts again at entry 0 ; 0x421a15-0x421a17
frame ret                                                        ; 0x421a1c
```
