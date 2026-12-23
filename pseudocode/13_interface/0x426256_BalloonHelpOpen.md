# 0x426256 BalloonHelpOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426256 |
| Name | BalloonHelpOpen |
| Range | 0x426256-0x4263d3 381 sha256:9c99142c0ceecf03ab8cea5f7403130e4219ae685b3ae7e79671c21d3953eeb5 |
| System | 13 |
| File | 13_interface/0x426256_BalloonHelpOpen.md |
| Status | written |
| Build order | 4 |
| Tracker | 851 |
| Rules | F37.10 |
| Arguments | cdecl; none |
| Returns | none (eax holds 0, which no caller uses) |
| Reads | 0x4bf6f0:i32 pointer x where the balloon opened (screen, set here by GetCursorPos); 0x4bf6f4:i32 pointer y where the balloon opened; 0x478184-0x478194:i32 x 4 rectangle template (left, top, right, bottom; all 0 in the exe, never written); 0x478194:i32 point template x (0, read and overwritten unused); 0x478198:i32 point template y (as x); 0x478178:ptr balloon text pointer; 0x47819c:text empty window title; 0x4dd8bc:u32 program handle |
| Writes | 0x4bf6f0-0x4bf6f8:i32 x 2 pointer x and y where the balloon opened (by GetCursorPos); 0x478178:ptr balloon text pointer (the text from 0x4261de, 0 when none); 0x478170:u32 balloon window (the new window, 0 when it could not be made); 0x47816c:u32 balloon open flag (set to 1 when the window is made); 0x478174:u32 balloon rest counter (set to 0) |
| Random | none |
| Calls | 0x465983; 0x4261de BalloonHelpTextAtPoint; 0x46598f; 0x46595f; 0x46597d; 0x465b3f; 0x465b0f; 0x465a19; 0x465a7f; 0x465953; 0x465989; 0x4659d1; 0x430287 DebugLogMessageWrite |
| Called by | 0x4263d3 BalloonHelpTimerStep; 0x45c8e5 LandingDialogMapClick |
| Data | fonts.json#windows_text; strings.json#tables.code_literals |
| Tests |  |

## What it does

Opens a balloon at the pointer: it takes the text under the pointer from BalloonHelpTextAtPoint 0x4261de and, when there is one, makes an XenoBalloonWnd child window of the active window sized to the text (DrawTextA measuring with stock font 12, plus 10 pixels in width and height) at the pointer plus half the cursor's width and height, moved left and up only as far as needed to end inside the parent's client area (no lower limit at 0). It sets the open flag when the window is made, writes "Couldn't Create Balloon Help" to the debug log through 0x430287 when it is not, and clears the rest counter in every case, also when there is no text.

## How it is used

Called by the balloon timer step 0x4263d3 once the pointer has rested 5 ticks with no balloon open and Balloon Help Enabled on, and by the landing dialog's map mouse routine 0x45c8e5 on a right-button press (message 0x204), with no rest and no test of the setting.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x38; push ebx; push esi; push edi ; 0x426256-0x42625e
GetCursorPos 0x465983(0x4bf6f0)     # the pointer's screen position into u32[0x4bf6f0] pointer x, u32[0x4bf6f4] pointer y ; 0x42625f-0x426264
ptr text = BalloonHelpTextAtPoint 0x4261de(0x4bf6f0)          ; 0x426269-0x42626e
u32[0x478178] balloon text pointer = text                    ; 0x426273
if text != 0     # no text: no balloon, only the rest counter is cleared ; 0x426278-0x42627a
    u32 parent = GetActiveWindow 0x46598f()     # the balloon is made a child of the active window ; 0x426280-0x426285
    copy 16 bytes from 0x478184 to text_rect     # i32 text_rect.left [ebp-0x28], .top [ebp-0x24], .right [ebp-0x20], .bottom [ebp-0x1c]; all four are 0 in the exe and nothing writes them ; 0x426287-0x426294
    i32 half_cursor_width = GetSystemMetrics 0x46595f(13)     # SM_CXCURSOR ; 0x426296-0x42629d
    half_cursor_width = half_cursor_width / 2     # signed, rounds toward zero (sar 1, then the shifted-out bit added back when negative) ; 0x42629f-0x4262a3
    i32 half_cursor_height = GetSystemMetrics 0x46595f(14)     # SM_CYCURSOR ; 0x4262a6-0x4262a8
    half_cursor_height = half_cursor_height / 2     # signed, rounds toward zero, as above ; 0x4262ad-0x4262b4
    u32 dc = GetDC 0x46597d(parent)                          ; 0x4262b7-0x4262bd
    u32 old_font = SelectObject 0x465b0f(dc, GetStockObject 0x465b3f(12))     # stock font 12, ANSI variable font ; 0x4262bf-0x4262cd
    DrawTextA 0x465a19(dc, text, -1, address of text_rect, 0x401)     # DT_CALCRECT + DT_CENTER: only measures, setting text_rect.right and .bottom to the text's width and height ; 0x4262d0-0x4262e2
    SelectObject 0x465b0f(dc, old_font)                      ; 0x4262e7-0x4262eb
    text_rect.right = text_rect.right + 10     # the balloon's width ; 0x4262f0
    text_rect.bottom = text_rect.bottom + 10     # the balloon's height ; 0x4262f4
    ReleaseDC 0x465a7f(parent, dc)                           ; 0x4262f8-0x4262fa
    i32 place_x = u32[0x478194]     # place_x at [ebp-0x10] and place_y at [ebp-0xc] are one 8-byte point; point template, 0 in the exe; overwritten below without being read ; 0x4262ff-0x426305
    i32 place_y = u32[0x478198]     # as above ; 0x426308-0x42630e
    place_x = half_cursor_width + u32[0x4bf6f0]     # pointer x ; 0x426311-0x426317
    place_y = u32[0x4bf6f4] + half_cursor_height     # pointer y ; 0x42631a-0x426322
    MapWindowPoints 0x465953(0, parent, address of place_x, 1)     # screen point to the parent's client point ; 0x426325-0x42632e
    GetClientRect 0x465989(parent, address of client_rect)     # i32 client_rect.left [ebp-0x38], .top [ebp-0x34], .right [ebp-0x30], .bottom [ebp-0x2c] ; 0x426333-0x426338
    i32 last_x = client_rect.right - text_rect.right         ; 0x42633d-0x426343
    if place_x >= last_x (signed), place_x = last_x     # min(place_x, last_x); the left edge is not kept ; 0x426346-0x426358
    i32 last_y = client_rect.bottom - text_rect.bottom       ; 0x42635b-0x426361
    if place_y >= last_y (signed), place_y = last_y     # min(place_y, last_y); the top edge is not kept ; 0x426364-0x426376
    u32 balloon = CreateWindowExA 0x4659d1(0, 0x47fa18 "XenoBalloonWnd", 0x47819c "" (empty title), 0x50000000 (child, visible), place_x, place_y, text_rect.right, text_rect.bottom, parent, 0, u32[0x4dd8bc] program handle, 0) ; 0x426379-0x4263a1
    u32[0x478170] balloon window = balloon                   ; 0x4263a6
    if balloon != 0                                          ; 0x4263ab-0x4263ad
        u32[0x47816c] balloon open flag = 1                  ; 0x4263af-0x4263b9
    else
        DebugLogMessageWrite 0x430287(0x47819d "Couldn't Create Balloon Help")     # writes the text to the debug log ; 0x4263bb-0x4263c0
    end
end
u32[0x478174] balloon rest counter = 0                       ; 0x4263c5-0x4263c7
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret ; 0x4263cc-0x4263d2
```
