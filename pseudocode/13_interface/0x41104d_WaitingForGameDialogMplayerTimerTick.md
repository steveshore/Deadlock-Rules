# 0x41104d WaitingForGameDialogMplayerTimerTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41104d |
| Name | WaitingForGameDialogMplayerTimerTick |
| Range | 0x41104d-0x411148 251 sha256:21e2b3230eb70804e0cb0781c23255b4a05c18ea67b473fd95bc240b633b318c |
| System | 13 |
| File | 13_interface/0x41104d_WaitingForGameDialogMplayerTimerTick.md |
| Status | written |
| Build order | 1 |
| Tracker | 446 |
| Rules | UI U1.2 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Waiting for Game box, template 10400); repaint:u32@[ebp+0xc] (not 0: repaint text 8 at once; the timer passes 1, the opening 0) |
| Returns | i32@eax 1 on the step that brought the count to 0, else 0 |
| Reads | 0x47010c:u32 timer handle of the Waiting for Game box, 0 when its countdown does not run; 0x470110:i32 seconds left of the Waiting for Game box (31 in the file, never set again); 0x4a1334:ptr text 'Deadlock is waiting for the master computer to start the game.'; 0x4704d5:text 'It has taken an unusually long amount of time to initiate the Deadlock game. ...' (address passed only); 0x470242:text 'Mplayer Game Notification' (address passed only); 0x481b0c:frame record 3 of sprite group 014, the message box picture (address passed only) |
| Writes | 0x47010c:u32 timer handle (0 when the count reaches 0); 0x470110:i32 seconds left (- 1 on each step while the timer runs); local text buffers |
| Random | none |
| Calls | 0x465a61; 0x4659ad; 0x465941; 0x461e8c; 0x465a55; 0x465a13; 0x45a5fc MessageBoxShow |
| Called by | 0x411148 WaitingForGameDialogMplayerTimerStart; 0x4559b6 WaitingForGameDialogProcedure |
| Data | dialogs.json#dialogs.10400; strings.json#tables.string_pointers; strings.json#tables.code_literals |
| Tests |  |

## What it does

One step of the Mplayer countdown of the Waiting for Game box: while timer 2 runs it counts 0x470110 down by one and sets text 8 to the plain text followed by 'Waiting for N seconds'; at 0 it enables Cancel (Quit Game), stops the timer, puts back the plain text and returns 1. Whenever the count is 0 after the step it shows the 'Mplayer Game Notification' box about the slow start.

## How it is used

Called by the opening step 0x411148 with argument 2 = 0 (no repaint) and by the box's procedure 0x4559b6 on timer 2 under Mplayer with argument 2 = 1; neither caller reads the result.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx; push esi; push edi     # text: 256 bytes at [ebp - 0x100] ; 0x41104d-0x411058
ptr dialog = argument 1                                      ; 0x411059
i32 count_ran_out = 0                                        ; 0x41105c
if u32[0x47010c] timer_handle != 0     # timer 2 is running  ; 0x41105e-0x411065
    i32[0x470110] seconds_left = i32[0x470110] - 1           ; 0x41106b
    if i32[0x470110] == 0                                    ; 0x411071
        EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 2), 1)     # control 2, Cancel renamed Quit Game: enabled ; 0x411073-0x41107e
        KillTimer 0x465941(dialog, 2)                        ; 0x411083-0x411086
        u32[0x47010c] timer_handle = 0                       ; 0x41108b-0x41108d
        string copy into text from u32[0x4a1334] "Deadlock is waiting for the master computer to start the game."     # inline strcpy with its closing 0: length by repne scasb, then rep movsd of length / 4 and rep movsb of length & 3 ; 0x411092-0x4110ba
        count_ran_out = 1     # then jumps to the setting of text 8 ; 0x4110bc-0x4110c1
    else
        ptr unit_word = 0x470384 "second"                    ; 0x4110d3
        if i32[0x470110] > 1 (signed), unit_word = 0x47037c "seconds"     # so "second" at 1 and at every negative count ; 0x4110c3-0x4110d1
        call 0x461e8c(address of text, 0x4704be "%s\n\n\nWaiting for %d %s", u32[0x4a1334], i32[0x470110], unit_word)     # C runtime sprintf; cdecl, the caller removes 20 bytes ; 0x4110d8-0x4110f6
    end
    SetDlgItemTextA 0x465a55(dialog, 8, address of text)     # control 8, the box's text ; 0x4110f9-0x411103
end
if argument 2 != 0     # repaint now                         ; 0x411108-0x41110c
    UpdateWindow 0x465a13(GetDlgItem 0x465a61(dialog, 8))    ; 0x41110e-0x411117
end
if i32[0x470110] == 0     # tested whether or not the timer runs: with no timer (SetTimer failed) and a count left at 0 by an earlier box, the notification shows at opening ; 0x41111c-0x411123
    MessageBoxShow 0x45a5fc(0x470242 "Mplayer Game Notification", 0x4704d5 "It has taken an unusually long amount of time to initiate the Deadlock game. ... the game master's computer. ... click 'Cancel' to return to your game room.", 4 (OK), 0 (no help), 0x481b0c (frame record 3 of sprite group 014)) ; 0x411125-0x411138
end
return count_ran_out                                         ; 0x41113d
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x41113f-0x411145
```
