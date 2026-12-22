# 0x410d28 ResynchingMachinesDialogMplayerTimerTick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410d28 |
| Name | ResynchingMachinesDialogMplayerTimerTick |
| Range | 0x410d28-0x410e1a 242 sha256:ee8c972ba5457cc4dcf827ec2f1362b159c0ea9a545e593536bf1c6a9baeb587 |
| System | 13 |
| File | 13_interface/0x410d28_ResynchingMachinesDialogMplayerTimerTick.md |
| Status | written |
| Build order | 1 |
| Tracker | 440 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Re-synching Machines box, template 10400); repaint:u32@[ebp+0xc] (not 0: repaint text 8 at once; the timer passes 1, the opening 0) |
| Returns | i32@eax 1 on the step that brought the count to 0, else 0 |
| Reads | 0x4700fc:u32 timer handle of the Re-synching Machines box, 0 when its countdown does not run; 0x470100:i32 seconds left of the Re-synching Machines box (31 in the file, never set again); 0x4a16bc:ptr text 'All the computers are being synchronized. ...'; 0x47025c:text 'It has taken an unusually long amount of time to sync the Deadlock game. ...' (address passed only); 0x470242:text 'Mplayer Game Notification' (address passed only); 0x481b0c:frame record 3 of sprite group 014, the message box picture (address passed only) |
| Writes | 0x4700fc:u32 timer handle (0 when the count reaches 0); 0x470100:i32 seconds left (- 1 on each step while the timer runs); local text buffers |
| Random | none |
| Calls | 0x465a61; 0x4659ad; 0x465941; 0x45a5fc MessageBoxShow; 0x461e8c; 0x465a55; 0x465a13 |
| Called by | 0x410e1a ResynchingMachinesDialogMplayerTimerStart; 0x44214a ResynchingMachinesDialogProcedure |
| Data | dialogs.json#dialogs.10400; strings.json#tables.string_pointers; strings.json#tables.code_literals |
| Tests |  |

## What it does

One step of the Mplayer countdown of the Re-synching Machines box: while timer 2 runs it counts 0x470100 down by one and sets text 8 to the box's text followed by 'Waiting for N seconds'. When the count reaches 0 it enables Quit Game, stops the timer, shows the 'Mplayer Game Notification' box about the slow synchronization, then puts back the plain text and returns 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x100; push ebx; push esi; push edi     # text: 256 bytes at [ebp - 0x100] ; 0x410d28-0x410d33
ptr dialog = argument 1                                      ; 0x410d34
i32 count_ran_out = 0                                        ; 0x410d37
if u32[0x4700fc] timer_handle != 0     # timer 2 is running  ; 0x410d39-0x410d40
    i32[0x470100] seconds_left = i32[0x470100] - 1           ; 0x410d46
    if i32[0x470100] == 0                                    ; 0x410d4c
        EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 2), 1)     # control 2, Cancel renamed Quit Game: enabled ; 0x410d4e-0x410d59
        KillTimer 0x465941(dialog, 2)                        ; 0x410d5e-0x410d61
        u32[0x4700fc] timer_handle = 0                       ; 0x410d66-0x410d68
        string copy into text from u32[0x4a16bc] "All the computers are being synchronized.  ..."     # inline strcpy with its closing 0: length by repne scasb, then rep movsd of length / 4 and rep movsb of length & 3 ; 0x410d6d-0x410d95
        MessageBoxShow 0x45a5fc(0x470242 "Mplayer Game Notification", 0x47025c "It has taken an unusually long amount of time to sync the Deadlock game. ... click 'Quit Game' to return to your game room.", 4 (OK), 0 (no help), 0x481b0c (frame record 3 of sprite group 014))     # shown before text 8 is set below, so the box behind still reads "Waiting for 1 second" ; 0x410d97-0x410daa
        count_ran_out = 1     # then jumps to the setting of text 8 ; 0x410daf-0x410db4
    else
        ptr unit_word = 0x470384 "second"                    ; 0x410dc6
        if i32[0x470100] > 1 (signed), unit_word = 0x47037c "seconds"     # so "second" at 1 and at every negative count ; 0x410db6-0x410dc4
        call 0x461e8c(address of text, 0x470366 "%s\n\nWaiting for %d %s", u32[0x4a16bc], i32[0x470100], unit_word)     # C runtime sprintf; cdecl, the caller removes 20 bytes ; 0x410dcb-0x410de9
    end
    SetDlgItemTextA 0x465a55(dialog, 8, address of text)     # control 8, the box's text ; 0x410dec-0x410df6
end
if argument 2 != 0     # repaint now                         ; 0x410dfb-0x410dff
    UpdateWindow 0x465a13(GetDlgItem 0x465a61(dialog, 8))    ; 0x410e01-0x410e0a
end
return count_ran_out                                         ; 0x410e0f
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8 ; 0x410e11-0x410e17
```
