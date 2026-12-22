# 0x4453c9 ReceiveTakeBackEndTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4453c9 |
| Name | ReceiveTakeBackEndTurn |
| Range | 0x4453c9-0x4453e2 25 sha256:e27d96aa9f6cc133fe949189336d8360145bf8e7af55b5e4376e47a905e63d11 |
| System | 2 |
| File | 02_turn_flow/0x4453c9_ReceiveTakeBackEndTurn.md |
| Status | written |
| Build order | 9 |
| Tracker | 1487;143 |
| Rules | T1 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 54 record) |
| Returns | none (eax is left as TakeBackEndTurnApply 0x445380 left it) |
| Reads | command + 0x10 (u16 player number), + 0x12 (u16 turn number) |
| Writes | none (TakeBackEndTurnApply 0x445380 writes) |
| Random | none |
| Calls | 0x445380 TakeBackEndTurnApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 54, Take back End Turn (spec T1): passes the player number (+ 0x10) and the turn (+ 0x12), both zero-extended, to TakeBackEndTurnApply 0x445380.

## How it is used

Its only caller is the command receiver 0x44717a (command 54). The command is sent by 0x4453e2.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4453c9-0x4453ca
ptr command = argument 1                                         ; 0x4453cc
u32 player_number = zx16(u16[command + 0x10])                    ; 0x4453cf
u32 turn = zx16(u16[command + 0x12])                             ; 0x4453d3
TakeBackEndTurnApply 0x445380(player_number, turn)                    ; 0x4453d7-0x4453d9
frame pop ebp; ret 4                                             ; 0x4453de-0x4453df
```
