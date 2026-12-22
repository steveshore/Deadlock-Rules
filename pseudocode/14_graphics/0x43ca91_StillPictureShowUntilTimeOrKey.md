# 0x43ca91 StillPictureShowUntilTimeOrKey
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43ca91 |
| Name | StillPictureShowUntilTimeOrKey |
| Range | 0x43ca91-0x43cb4e 189 sha256:807329eb486e76035e9b97d33c7276f78eeb611058a24ed46d12abb26fd3719f |
| System | 14 |
| File | 14_graphics/0x43ca91_StillPictureShowUntilTimeOrKey.md |
| Status | written |
| Build order | 5 |
| Tracker | 1300 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 0x10; frames:ptr@[ebp+8] (frame list of 16-byte records laid side by side, ended by a width of 0); colors:ptr@[ebp+0xc] (color table for palette entries 10 to 245); time_limit:u32@[ebp+0x10] (milliseconds: 3,000, 7,000 or 45,000; -1 for no limit); text:ptr@[ebp+0x14] (text drawn on the picture, 0 for none) |
| Returns | none (eax is 0) |
| Reads | frames +0x4:i16 width of each record, +0x6:i16 height of the first; 0x4dd8ec:i32 screen width; 0x4dd8f0:i32 screen height; 0x4dd8c4:u32 main window; 0x4dd91c:u32 exit flag; 0x47fa8c:u32 wait-for-key flag |
| Writes | 0x47fa8c:u32 wait-for-key flag (1 while waiting, 0 at the end); a StillPic window made by StillPictureWindowMake 0x43c940 and destroyed |
| Random | none |
| Calls | 0x43c940 StillPictureWindowMake; 0x465b81; 0x4411b8 WaitLoopMessagePump; 0x4659c5 |
| Called by | 0x436d06 GameEndMessageHandler; 0x43cb4e StartupIntroductionAndSettingsFileLoad |
| Data | none |
| Tests |  |

## What it does

Shows a still picture made of the frame list laid side by side (width the sum of the frame widths, height the first frame's) in a StillPic window centered on the screen (rounded toward zero), then pumps messages (0x4411b8) until the time limit has passed (an unsigned test of the elapsed timeGetTime milliseconds; -1 never), a key or left button press clears 0x47fa8c, or the program is quitting (0x4dd91c), and destroys the window.

## How it is used

The introduction's version and copyright texts (UI U1.1) and the game-end stills when the movie cannot play (UI .143006).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x43ca91-0x43ca96
u32 time_limit = argument 3     # milliseconds to show the still; -1 for no limit ; 0x43ca97
ptr frames = argument 1     # frame list: 16-byte frame records (+4 i16 width, +6 i16 height), ended by a record of width 0 ; 0x43ca9a
i32 total_width = 0                                          ; 0x43ca9d
i32 index = 0                                                ; 0x43ca9f
while u16[frames + index * 16 + 0x4] != 0     # tested before each pass; jumps to the test first ; 0x43caa1, 0x43cab0-0x43cabb
    total_width = total_width + sx16(i16[frames + index * 16 + 0x4])     # the frames lie side by side ; 0x43caa3-0x43caad
    index = index + 1                                        ; 0x43caaf
end
i32 x = (u32[0x4dd8ec] - total_width) / 2     # 0x4dd8ec screen width; sar then adc of the carry when negative: rounds toward zero ; 0x43cabd-0x43cac8
i32 y = (u32[0x4dd8f0] - sx16(i16[frames + 0x6])) / 2     # 0x4dd8f0 screen height minus the first frame's height; rounds toward zero ; 0x43cacb-0x43cadb
ptr window = StillPictureWindowMake 0x43c940(u32[0x4dd8c4], x, y, total_width, frames, argument 2, 0xa, 0xec, argument 4)     # parent the main window 0x4dd8c4; argument 2 the color table, palette entries 10 to 245 (236 entries); argument 4 the text drawn on the picture or 0 ; 0x43cade-0x43cafa
u32 start_time = timeGetTime 0x465b81()                      ; 0x43cafc-0x43cb01
u32[0x47fa8c] = 1     # wait-for-key flag: a key or left button press in the message pump clears it ; 0x43cb03
while u32[0x4dd91c] == 0 and u32[0x47fa8c] != 0     # 0x4dd91c exit flag; tested before each pass; jumps to the test first ; 0x43cb0d, 0x43cb24-0x43cb34
    if time_limit != -1                                      ; 0x43cb0f-0x43cb12
        if timeGetTime 0x465b81() - start_time > time_limit (unsigned), break     # time is up ; 0x43cb14-0x43cb1d
    end
    WaitLoopMessagePump 0x4411b8()     # runs the message pump once (WM_KEYDOWN or WM_LBUTTONDOWN clears 0x47fa8c; WM_QUIT sets 0x4dd91c) ; 0x43cb1f
end
if window != 0                                               ; 0x43cb36-0x43cb38
    DestroyWindow 0x4659c5(window)                           ; 0x43cb3a-0x43cb3b
end
u32[0x47fa8c] = 0                                            ; 0x43cb40-0x43cb42
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10           ; 0x43cb47-0x43cb4b
```
