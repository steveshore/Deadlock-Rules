# 0x453b1b VideoWindowMoveToMultipleOfFour
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x453b1b |
| Name | VideoWindowMoveToMultipleOfFour |
| Range | 0x453b1b-0x453b46 43 sha256:6094ce7b69ce67552dc6d6227797eaebaa327cd7c725caf06fee3ab8799c2c66 |
| System | 15 |
| File | 15_sound_video/0x453b1b_VideoWindowMoveToMultipleOfFour.md |
| Status | written |
| Build order | 0 |
| Tracker | 1852 |
| Rules | UI U11 |
| Arguments | stdcall ret 8; window:u32@[ebp+8] (the video window); position:u32@[ebp+0xc] (WM_MOVE lParam: x in the low 16 bits, y in the high 16 bits) |
| Returns | none |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x465a2b |
| Called by | 0x453c2e VideoWindowProcedure |
| Data | audio_video.json#tables.video_rules |
| Tests |  |

## What it does

When the window's new x is not a multiple of 4, moves it (SetWindowPos with SWP_NOSIZE and SWP_NOZORDER) to x = (x + 1) rounded down to a multiple of 4, kept to 16 bits, and the same y (the upper 16 bits read signed); so x of 1 or 2 more than a multiple of 4 goes down and 3 more goes up.

## How it is used

The WM_MOVE case of the video window procedure 0x453c2e.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x453b1b-0x453b1c
u32 position = argument 2     # WM_MOVE lParam: x in the low 16 bits, y in the high 16 bits ; 0x453b1e
if (trunc8(position) & 3) != 0     # x is not a multiple of 4    ; 0x453b21-0x453b23
    i32 y = sx16(trunc16(position >> 16))     # the upper 16 bits read signed (sar)  ; 0x453b2b-0x453b2d
    u32 x = (position + 1) & 0xfffc     # x + 1 rounded down to a multiple of 4, kept to 16 bits (not sign-extended) ; 0x453b31-0x453b32
    SetWindowPos 0x465a2b(argument 1, 0, x, y, 0, 0, 5)     # window; insert after 0 (HWND_TOP); width 0, height 0; flags 5 = SWP_NOSIZE + SWP_NOZORDER ; 0x453b25-0x453b29, 0x453b30, 0x453b37-0x453b3d
end
frame pop ebp; ret 8                                             ; 0x453b42-0x453b43
```
