# 0x4464b1 SendEndTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4464b1 |
| Name | SendEndTurn |
| Range | 0x4464b1-0x4464f7 70 sha256:548eb8c0100838802fbf2544d24c424d21815499fc6c29b8ee0f9a004fa66b7d |
| System | 2 |
| File | 02_turn_flow/0x4464b1_SendEndTurn.md |
| Status | written |
| Build order | 22 |
| Tracker | 1549 |
| Rules | T1; T8 |
| Arguments | stdcall ret 4; player_number:i32@[ebp+8] (player slot 0 to 6: the local player, a computer colony or, from the countdown, any colony in play) |
| Returns | none |
| Reads | 0x4ed514:u8 player records + 8 turn done (0x25e-byte records from 0x4ed50c); 0x4ed500:u32 turn number |
| Writes | 0x4ed514:u8 player records + 8 turn done (set to 1); the network command through 0x446945 |
| Random | none |
| Calls | 0x446945 SendCommand; 0x4361eb LastPlayerCountdownStartWhenDue; 0x424174 PlayerTurnBoxesDraw |
| Called by | 0x4356eb EndTurnCommand; 0x43611a TurnCountdownTimerStep; 0x4362ca AllPlayersOrdersGive; 0x441d70 EndTurnOfAllComputerColonies |
| Data | none |
| Tests |  |

## What it does

When the player's turn is not yet done, sends command 48 (End Turn: player number, turn number) to the other machines through 0x446945, marks the turn done on this machine (player record + 8 = 1), starts the Last Player countdown if it is now due (0x4361eb) and redraws the status panel (0x424174); when the turn is already done it does nothing.

## How it is used

Called for the local player by End Turn 0x4356eb, for each computer colony by 0x4362ca and 0x441d70, and for every colony in play not yet done by the countdown when it runs out (TurnCountdownTimerStep 0x43611a). The receiver on the other machines, ReceiveEndTurn 0x446463, does the same marking without sending. 0x446945 sends nothing when the game is not networked.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                        ; 0x4464b1-0x4464b4
i32 player_number = argument 1                                ; 0x4464b5
if u8[0x4ed514 + player_number * 0x25e] == 0     # player record + 8 turn done ; 0x4464b8-0x4464c6
    SendCommand 0x446945(player_number, 0x30, u32[0x4ed500] turn_number, 0, 0)     # sends command 48, End Turn, to the other machines; nothing when the game is not networked ; 0x4464c8-0x4464d5
    u8[0x4ed514 + player_number * 0x25e] = 1     # turn done on this machine ; 0x4464da-0x4464e0
    LastPlayerCountdownStartWhenDue 0x4361eb()                 ; 0x4464e8
    PlayerTurnBoxesDraw 0x424174()     # redraws each player's turn-done box (network games only) ; 0x4464ed
end
frame pop ebx; pop ebp; ret 4                                 ; 0x4464f2-0x4464f4
```
