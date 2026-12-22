# 0x446463 ReceiveEndTurn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446463 |
| Name | ReceiveEndTurn |
| Range | 0x446463-0x4464b1 78 sha256:930f39d7a95f0259ac6ba03232d9d2f3db4c8d1e82e8de9fdb1286134061392c |
| System | 2 |
| File | 02_turn_flow/0x446463_ReceiveEndTurn.md |
| Status | written |
| Build order | 8 |
| Tracker | 1548;137 |
| Rules | T1 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 48 record) |
| Returns | none (eax is left as the last call left it) |
| Reads | command + 0x10 (u16 player number), + 0x12 (u16 turn number); 0x4ed500:u32 turn number; 0x4ed514:u8 player records + 8 turn done (0x25e-byte records from 0x4ed50c, indexed by the command's player number) |
| Writes | 0x4ed514:u8 player records + 8 turn done (set to 1) |
| Random | none |
| Calls | 0x4361eb LastPlayerCountdownStartWhenDue; 0x424174 PlayerTurnBoxesDraw; 0x430287 DebugLogMessageWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 48, End Turn (spec T1): when the command's turn (+ 0x12) is the current turn number, it sets the turn-done byte of the command's player (+ 0x10) if not yet set, runs the Last Player check (0x4361eb) and redraws the turn-done panel (0x424174); for any other turn it only writes 'Bad End Turn in NetTurnDone' to DEBUG.TXT (0x430287).

## How it is used

Its only caller is the command receiver 0x44717a (command 48). The command is sent by 0x4464b1, which also sets the mark on the sending machine.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x446463-0x446464
ptr command = argument 1                                         ; 0x446466
u32 player_number = zx16(u16[command + 0x10])                    ; 0x446469
u32 turn = zx16(u16[command + 0x12])                             ; 0x44646d
if turn == u32[0x4ed500]     # turn number                       ; 0x446471-0x446477
    if u8[0x4ed514 + player_number * 0x25e] == 0     # player + 8 turn done ; 0x446479-0x446487
        u8[0x4ed514 + player_number * 0x25e] = 1                 ; 0x446489-0x44648f
    end
    LastPlayerCountdownStartWhenDue 0x4361eb()                   ; 0x446497
    PlayerTurnBoxesDraw 0x424174()     # redraw the panel that shows each player's turn-done mark; then jumps over the log line ; 0x44649c-0x4464a1
else
    DebugLogMessageWrite 0x430287(0x4804cc)     # write 'Bad End Turn in NetTurnDone' to DEBUG.TXT ; 0x4464a3-0x4464a8
end
frame pop ebp; ret 4                                             ; 0x4464ad-0x4464ae
```
