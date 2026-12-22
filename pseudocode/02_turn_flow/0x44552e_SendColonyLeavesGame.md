# 0x44552e SendColonyLeavesGame
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44552e |
| Name | SendColonyLeavesGame |
| Range | 0x44552e-0x44554e 32 sha256:418994fad86bfdab8875343c260e1198bb1f4d4f2cf36582c1ae278201b71583 |
| System | 2 |
| File | 02_turn_flow/0x44552e_SendColonyLeavesGame.md |
| Status | written |
| Build order | 22 |
| Tracker | 1493 |
| Rules | T7; F25.1 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number of the leaving colony, 0 to 6) |
| Returns | none (eax as 0x441d98 leaves it) |
| Reads | none |
| Writes | none (0x446945 and 0x441d98 write) |
| Random | none |
| Calls | 0x446945 SendCommand; 0x441d98 ColonyLeavesGameApply |
| Called by | 0x442929 HomeTerritoryLostSurrenderPrompt; 0x44554e ReceiveSessionDisconnected; 0x446dd6 NetworkSessionDropPlayer |
| Data | none |
| Tests |  |

## What it does

Sender of command 13: broadcasts command 13 for the colony (0x446945(player, 13, 0, 0, 0), the player number in the record's 16-bit value + 0x10), then removes the colony on this machine (0x441d98).

## How it is used

Called when the local player accepts surrender (0x442929, F25.1), when the local player leaves a network game (0x446dd6, with the local player), and by the Player Disconnected receiver 0x44554e.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x44552e-0x445531
i32 player = argument 1     # the leaving colony's player number ; 0x445532
SendCommand 0x446945(player, 0xd, 0, 0, 0)     # send command 13 to every machine (player number in the record's 16-bit value + 0x10) ; 0x445535-0x44553e
ColonyLeavesGameApply 0x441d98(player)     # then remove the colony here ; 0x445543-0x445544
frame pop ebx; pop ebp; ret 4                                    ; 0x445549-0x44554b
```
