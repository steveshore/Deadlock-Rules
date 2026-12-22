# 0x41d566 ComputerTaskForcesDebugDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d566 |
| Name | ComputerTaskForcesDebugDialogCommand |
| Range | 0x41d566-0x41d5d4 110 sha256:042d7e201cefae2b1e7c7e08e36291cb37f515a931e437d05478312639e4df8a |
| System | 13 |
| File | 13_interface/0x41d566_ComputerTaskForcesDebugDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 662 |
| Rules | UI U6.6 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of dialog 9050 AI Task Forces); control:u16@[ebp+0xc] (the control id; only the low 16 bits are read) |
| Returns | none |
| Reads | 0x470ce4:i32 player shown in the computer debug dialogs; 0x47fb48:i32 player count; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c) |
| Writes | 0x470ce4:i32 player shown in the computer debug dialogs |
| Random | none |
| Calls | 0x4659a7; 0x41d32c ComputerTaskForcesDialogTextsFill |
| Called by | 0x41d5d4 ComputerTaskForcesDebugDialogProcedure |
| Data | dialogs.json#dialogs.9050 |
| Tests |  |

## What it does

Handles the commands of the AI Task Forces debug dialog: OK (1) closes it with 0; Next Player (21) moves 0x470ce4 forward, wrapping at the player count, to the next player whose type is 3 or more and refills the texts. When it comes back to the starting player without finding one it stops with no refill.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x41d566-0x41d567
i32 starting_player = i32[0x470ce4] shown_player             ; 0x41d569
u16 control = u16 argument 2     # the control id            ; 0x41d56e
if control == 1     # OK                                     ; 0x41d572-0x41d575
    EndDialog 0x4659a7(argument 1, 0)     # then jumps to the frame exit ; 0x41d57f-0x41d589
else if control == 21     # Next Player (control - 1 - 0x14) ; 0x41d577-0x41d57b
    while i32[0x470ce4] != starting_player     # tested at the end of each pass; the first pass always runs; never false when the starting value is at or above the player count and no player has type 3 or more ; 0x41d5c8-0x41d5ce
        i32[0x470ce4] shown_player = i32[0x470ce4] + 1       ; 0x41d58b
        if i32[0x470ce4] >= i32[0x47fb48] player_count (signed) ; 0x41d591-0x41d59d
            i32[0x470ce4] shown_player = 0                   ; 0x41d59f-0x41d5a1
        end
        if sx8(i8[0x4ed50d + i32[0x470ce4] * 0x25e]) >= 3 (signed)     # player record + 1, the player type: 3 or more is a computer player; signed product, lower 32 bits kept ; 0x41d5a7-0x41d5bc
            ComputerTaskForcesDialogTextsFill 0x41d32c(argument 1) ; 0x41d5be-0x41d5c1
            return     # jumps to the frame exit             ; 0x41d5c6
        end
    end
else
    nothing is done     # any other command                       ; 0x41d57d
end
frame pop ebp; ret 8                                         ; 0x41d5d0-0x41d5d1
```
