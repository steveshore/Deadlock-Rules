# 0x45bb67 RaceDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45bb67 |
| Name | RaceDialogCommand |
| Range | 0x45bb67-0x45bbe9 130 sha256:1f5d4b00d2826f8970a6914e93a7fcbeefde51a41ccadfc90b61f4110d5f2705 |
| System | 13 |
| File | 13_interface/0x45bb67_RaceDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 1990 |
| Rules | T4 + F37.7 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the Select Your Race window, 9800); command:u32@[ebp+0xc] (the WM_COMMAND wParam from 0x45bbe9: control id in the lower 16 bits, the only part read) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4af1b0:i32 selected race (0 to 6); 0x57f2e8:i32 race picker (player number of the colony picking now); 0x4dd920:u32 local player |
| Writes | 0x4af1b0:i32 selected race (control id less 10 when a race button 10 to 16 picks a race other than the selected one) |
| Random | none |
| Calls | 0x45b95f RaceDialogSelectedRaceShow; 0x45417a MovieAndAdvisorClipWindowsClose; 0x43b9d9 HelpDialogOpenAtEntry; 0x44685c SendRaceChoice |
| Called by | 0x45bbe9 RaceDialogProcedure |
| Data | dialogs.json#dialogs.9800; strings.json#tables.help_tree |
| Tests |  |

## What it does

Handles the Select Your Race dialog's commands (9800, spec T4) by the lower 16 bits of wParam: a race button 10 to 16 makes race id - 10 the selected race (0x4af1b0) and shows it (0x45b95f), unless it already is; Advice (9) closes the race movie (0x45417a), opens the help at the Racial Abilities topic (0x43b9d9, topic 10, entry -1) and shows the selected race again, now as its still; OK (1) sends the selected race as command 47 (SendRaceChoice 0x44685c) only when the local player is the one picking. Any other id, Esc (2) included, does nothing.

## How it is used

Called by the dialog's procedure 0x45bbe9 on WM_COMMAND with (window, wParam). Draw order: it draws no random number itself; OK's SendRaceChoice 0x44685c sends through SendCommand 0x446945 (no draw: it waits and applies received commands only for a computer player, 0x446989, never for the human picker here) and then applies the pick with RaceChoiceApply 0x45bc7c, which for a human picker makes one second-generator draw through RaceDialogPickerAdvance 0x45b8cb (FreeRaceRandomPick 0x45b76c at 0x45b91e, RandomBelowLimit(7) at 0x45b783) when the round is not over; the race buttons and Advice draw nothing (0x45417a, 0x43b9d9, 0x45b95f draw none), though while the modal help is open its message loop still passes the dialog's 500-millisecond timer ticks to 0x45b9d9 (standard Windows behavior, not checked in play), whose computer picks draw as 0x45b9d9 says.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45bb67-0x45bb68
u32 command = argument 2     # the WM_COMMAND wParam from 0x45bbe9: control id in the lower 16 bits (the only part tested), notification code in the upper 16 bits ; 0x45bb6a
u32 work = command                                               ; 0x45bb6d
if trunc16(work - 1) == 0     # control id 1, OK ; 0x45bb6f-0x45bb72
    if u32[0x57f2e8] race_picker == u32[0x4dd920] local_player     # only when the local player is the one picking ; 0x45bbc7-0x45bbd2
        SendRaceChoice 0x44685c(u32[0x57f2e8], u32[0x4af1b0] selected_race)     # command 47, applied on this machine too ; 0x45bbd4-0x45bbe0
    end
else if trunc16(work - 1 - 8) == 0     # control id 9, Advice ; 0x45bb74-0x45bb78
    MovieAndAdvisorClipWindowsClose 0x45417a()     # destroys the race movie window, control 17, for the rest of the dialog (UI U6.1) ; 0x45bba6
    HelpDialogOpenAtEntry 0x43b9d9(argument 1, 10, -1)     # help topic 10, Racial Abilities, at the topic's own entry ; 0x45bbab-0x45bbb2
    RaceDialogSelectedRaceShow 0x45b95f(argument 1, u32[0x4af1b0] selected_race)     # the selected race again, as a still now that control 17 is gone ; 0x45bbb7-0x45bbc5
else if trunc16(work - 1 - 8 - 1) < 7 (unsigned)     # sub dx, 7 borrows: control ids 10 to 16, the race buttons; any other id does nothing (jumps to the frame exit) ; 0x45bb7a-0x45bb81
    i32 race = zx16(trunc16(command)) - 10     # 0 to 6 ; 0x45bb83-0x45bb86
    if race != u32[0x4af1b0] selected_race                       ; 0x45bb89-0x45bb8f
        u32[0x4af1b0] selected_race = race                       ; 0x45bb91
        RaceDialogSelectedRaceShow 0x45b95f(argument 1, u32[0x4af1b0])     # its description and movie (or still) ; 0x45bb96-0x45bba4
    end
end
frame pop ebp; ret 8                                             ; 0x45bbe5-0x45bbe6
```
