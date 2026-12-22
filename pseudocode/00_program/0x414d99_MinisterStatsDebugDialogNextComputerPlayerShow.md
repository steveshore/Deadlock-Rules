# 0x414d99 MinisterStatsDebugDialogNextComputerPlayerShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414d99 |
| Name | MinisterStatsDebugDialogNextComputerPlayerShow |
| Range | 0x414d99-0x414dea 81 sha256:01228ba4a5c7b86687597b660411be5457abc1f4214e78f99608f6e9f88f5e80 |
| System | 0 |
| File | 00_program/0x414d99_MinisterStatsDebugDialogNextComputerPlayerShow.md |
| Status | written |
| Build order | 2 |
| Tracker | 518 |
| Rules |  |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of dialog 5000 Minister Stats) |
| Returns | none |
| Reads | 0x470ce4:i32 player shown in the computer debug dialogs; 0x47fb48:i32 player count; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c) |
| Writes | 0x470ce4:i32 player shown in the computer debug dialogs |
| Random | none |
| Calls | 0x414af8 MinisterStatsDebugDialogFill |
| Called by | 0x414dea MinisterStatsDebugDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Next AI button of the Minister Stats debug dialog (5000): moves the shown player 0x470ce4 forward, wrapping to 0 at the player count, to the next player whose type is 3 or more (a computer player; the starting one counts after a full turn) and refills the dialog (0x414af8). When it comes back to the starting player without finding one it stops with no refill.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x414d99-0x414d9a
i32 starting_player = i32[0x470ce4] shown_player             ; 0x414d9c
while i32[0x470ce4] != starting_player     # tested at the end of each pass; the first pass always runs; never false when the starting value is at or above the player count and no player has type 3 or more ; 0x414dde-0x414de4
    i32[0x470ce4] shown_player = i32[0x470ce4] + 1           ; 0x414da1
    if i32[0x470ce4] >= i32[0x47fb48] player_count (signed)  ; 0x414da7-0x414db3
        i32[0x470ce4] shown_player = 0                       ; 0x414db5-0x414db7
    end
    if sx8(i8[0x4ed50d + i32[0x470ce4] * 0x25e]) >= 3 (signed)     # player record + 1, the player type: 3 or more is a computer player; signed product, lower 32 bits kept ; 0x414dbd-0x414dd2
        MinisterStatsDebugDialogFill 0x414af8(argument 1)    ; 0x414dd4-0x414dd7
        return     # jumps to the frame exit                 ; 0x414ddc
    end
end
frame pop ebp; ret 4                                         ; 0x414de6-0x414de7
```
