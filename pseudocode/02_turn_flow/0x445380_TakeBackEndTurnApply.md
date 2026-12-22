# 0x445380 TakeBackEndTurnApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445380 |
| Name | TakeBackEndTurnApply |
| Range | 0x445380-0x4453c9 73 sha256:52edf06c0bbaf17df6e66bccaaf092bb0c937b76f64071d16773fcd389b19d0c |
| System | 2 |
| File | 02_turn_flow/0x445380_TakeBackEndTurnApply.md |
| Status | written |
| Build order | 8 |
| Tracker | 1486 |
| Rules | T1 |
| Arguments | stdcall ret 8; player_number:i32@[ebp+8] (player slot 0 to 6, not checked here); turn:u32@[ebp+0xc] (the turn the take-back was given in) |
| Returns | none (eax is left as 0x424174 left it) |
| Reads | 0x4ed514:u8 player records + 8 turn done (0x25e-byte records from 0x4ed50c, indexed by the player number); 0x4ed500:u32 turn number |
| Writes | 0x4ed514:u8 player records + 8 turn done (set to 0) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x4361eb LastPlayerCountdownStartWhenDue; 0x424174 PlayerTurnBoxesDraw |
| Called by | 0x4453c9 ReceiveTakeBackEndTurn; 0x4453e2 SendTakeBackEndTurn |
| Data | none |
| Tests |  |

## What it does

Takes back a player's End Turn (command 54, spec T1): when the player's turn-done byte is set and the given turn is the current turn number, the byte is cleared; otherwise 'Illegal un-end turn' is written to DEBUG.TXT (0x430287) and nothing changes. Either way it then runs the Last Player check (0x4361eb) and redraws the turn-done panel (0x424174).

## How it is used

Called by the command 54 receiver ReceiveTakeBackEndTurn 0x4453c9, and on the local machine by the sender 0x4453e2, which sends command 54 with the current turn number and then calls it with the same values.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x445380-0x445381
i32 player_number = argument 1                                   ; 0x445383
if u8[0x4ed514 + player_number * 0x25e] != 0 and argument 2 == u32[0x4ed500]     # player + 8 turn done; turn = turn number ; 0x445386-0x44539f
    u8[0x4ed514 + player_number * 0x25e] = 0     # the turn is no longer done; then jumps over the log line ; 0x4453a1-0x4453af
else
    DebugLogMessageWrite 0x430287(0x4801cc)     # write 'Illegal un-end turn' to DEBUG.TXT ; 0x4453b1-0x4453b6
end
LastPlayerCountdownStartWhenDue 0x4361eb()                       ; 0x4453bb
PlayerTurnBoxesDraw 0x424174()     # redraw the panel that shows each player's turn-done mark ; 0x4453c0
frame pop ebp; ret 8                                             ; 0x4453c5-0x4453c6
```
