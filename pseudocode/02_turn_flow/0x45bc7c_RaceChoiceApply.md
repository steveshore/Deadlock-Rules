# 0x45bc7c RaceChoiceApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45bc7c |
| Name | RaceChoiceApply |
| Range | 0x45bc7c-0x45bcef 115 sha256:27e3d589627302cbf0d804013e3a8f38cb6a702a5773d6702cf91e694d948caf |
| System | 2 |
| File | 02_turn_flow/0x45bc7c_RaceChoiceApply.md |
| Status | written |
| Build order | 9 |
| Tracker | 1992 |
| Rules | T4 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); race:i32@[ebp+0xc] (race 0 to 6) |
| Returns | none |
| Reads | 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c); 0x57f2f0:ptr Select Your Race dialog window handle (set by 0x45ba81, never cleared); 0x4af1d0:i32 early race pick count |
| Writes | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x57f2f4:u32 early race pick queue, player of entry (8-byte entries, 0x57f2f4 + 8 x count); 0x57f2f8:u32 early race pick queue, race of entry (0x57f2f8 + 8 x count); 0x4af1d0:i32 early race pick count (+1, no limit) |
| Random | none |
| Calls | 0x4411b8 WaitLoopMessagePump; 0x45b8cb RaceDialogPickerAdvance; 0x430287 DebugLogMessageWrite |
| Called by | 0x44685c SendRaceChoice; 0x4468d6 ReceiveRaceChoice |
| Data | none |
| Tests |  |

## What it does

Applies command 47 (spec T4 .149529): for a player of type below 3 (a human) it stores the race in the player record (+2), waits, handling window messages, until the Select Your Race dialog has been opened, and moves the dialog's picker on (0x45b8cb); for a computer colony (type 3 or more) it only adds {player, race} to the early pick queue and writes 'Early Select Race' to DEBUG.TXT.

## How it is used

The sender 0x44685c (the local picker's OK, 0x45bb67) sends command 47 and then calls it on its own machine; the receiver 0x4468d6 calls it with the capsule's 16-bit values +0x10 (player) and +0x12 (race). Draw order: it draws nothing itself; for a human it makes the one second-generator draw of RaceDialogPickerAdvance 0x45b8cb (FreeRaceRandomPick 0x45b76c at 0x45b91e) when the round is not over; the message pump 0x4411b8 it may run while waiting passes messages to other window procedures.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45bc7c-0x45bc7d
i32 race = argument 2                                            ; 0x45bc7f
i32 player = argument 1                                          ; 0x45bc82
if sx8(i8[0x4ed50d + player * 0x25e]) player_type < 3 (signed)     # player records + 1 (0x25e-byte records from 0x4ed50c); signed product, lower 32 bits kept; a human (1, 2), none (0) or unclaimed (-1) ; 0x45bc85-0x45bc96
{
    u8[0x4ed50e + player * 0x25e] = trunc8(race)     # player record + 2: race ; 0x45bc98-0x45bc9e
    while u32[0x57f2f0] race_dialog_window == 0     # tested at the top; the jump at 0x45bca5 goes to the test first; wait until the Select Your Race dialog has been opened ; 0x45bca5, 0x45bcac-0x45bcb3
    {
        WaitLoopMessagePump 0x4411b8()     # handle one waiting window message, if any; its result (1 on a quit message) is not used ; 0x45bca7
    }
    RaceDialogPickerAdvance 0x45b8cb(u32[0x57f2f0])     # the turn passes to the next picker of the dialog ; 0x45bcb5-0x45bcbb
    return     # jumps to the frame exit                         ; 0x45bcc0
}
# a computer colony (type 3 or more): the pick is queued
u32[0x57f2f4 + i32[0x4af1d0] early_pick_count * 8] early_pick_queue_player = player ; 0x45bcc2-0x45bcc8
u32[0x57f2f8 + i32[0x4af1d0] * 8] early_pick_queue_race = race   ; 0x45bccf-0x45bcd4
u32[0x4af1d0] = u32[0x4af1d0] + 1     # no limit is tested       ; 0x45bcdb
DebugLogMessageWrite 0x430287(0x4af272 'Early Select Race')     # a line in DEBUG.TXT ; 0x45bce1-0x45bce6
frame pop ebp; ret 8                                             ; 0x45bceb-0x45bcec
```
