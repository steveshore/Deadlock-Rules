# 0x4453e2 SendTakeBackEndTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4453e2 |
| Name | SendTakeBackEndTurn |
| Range | 0x4453e2-0x44540c 42 sha256:08dda15d294bdc2a34a6eb392b5d52038d5f544eb72bae5704cbb1f95141b2cc |
| System | 2 |
| File | 02_turn_flow/0x4453e2_SendTakeBackEndTurn.md |
| Status | written |
| Build order | 23 |
| Tracker | 1488 |
| Rules | T1; F37.11 |
| Arguments | stdcall ret 4; player_number:i32@[ebp+8] (player slot 0 to 6; the waiting box passes the local player 0x4dd920) |
| Returns | none |
| Reads | 0x4ed500:u32 turn number |
| Writes | the network command through 0x446945; player record + 8 turn done through TakeBackEndTurnApply 0x445380 |
| Random | none |
| Calls | 0x446945 SendCommand; 0x445380 TakeBackEndTurnApply |
| Called by | 0x45f184 WaitEndTurnDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Sends command 54 (take back End Turn: player number, turn number) to the other machines through 0x446945, then applies it on this machine with TakeBackEndTurnApply 0x445380, which itself checks the turn number and that the turn was ended (spec T1 .148811).

## How it is used

Called by the waiting box procedure 0x45f184 for its Continue Turn button (spec F37.11 .412799); its receiver on the other machines is ReceiveTakeBackEndTurn 0x4453c9. 0x446945 sends nothing when the game is not networked.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                        ; 0x4453e2-0x4453e5
i32 player_number = argument 1                                ; 0x4453e6
SendCommand 0x446945(player_number, 0x36, u32[0x4ed500] turn_number, 0, 0)     # sends command 54, take back End Turn, to the other machines; nothing when the game is not networked ; 0x4453e9-0x4453f6
TakeBackEndTurnApply 0x445380(player_number, u32[0x4ed500] turn_number)     # applies it on this machine ; 0x4453fb-0x445402
frame pop ebx; pop ebp; ret 4                                 ; 0x445407-0x445409
```
