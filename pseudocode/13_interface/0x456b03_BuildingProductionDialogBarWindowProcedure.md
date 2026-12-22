# 0x456b03 BuildingProductionDialogBarWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456b03 |
| Name | BuildingProductionDialogBarWindowProcedure |
| Range | 0x456b03-0x456c74 369 sha256:90cc8b32981c8f9fce04e7c3d80692274273ca1e7cf6f03db7b0fe55ec0d464f |
| System | 13 |
| File | 13_interface/0x456b03_BuildingProductionDialogBarWindowProcedure.md |
| Status | written |
| Build order | 5 |
| Tracker | 1918 |
| Rules | UI U6.3; UI U3 |
| Arguments | stdcall ret 0x10; bar_window:ptr@[ebp+8] (bar control 38 to 42 of Building Production); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_MOUSEMOVE: bit 0 left button down); long_parameter:u32@[ebp+0x14] (mouse messages: the position, x in the low 16 bits) |
| Returns | i32@eax the result of DefWindowProcA, for every message |
| Reads | 0x499c20:u32 tutorial runs; 0x499c34:u32 current tutorial step; 0x4aef8c:u32 bar button held, for the bar control 0x456b03; 0x57eb40:ptr building record of the Building Production screen; building + 2 (i16 flags, bit 0x100 << row = bar locked), + 0x19 (5 x i8 bar shares); 0x4aeff2:text "%d%%" |
| Writes | 0x4aef8c:u32 bar button held, for the bar control 0x456b03 (1 on a press, 0 on a release); 0x57eb44:i32 shares of bars 0 to 4 before the change (5 x i32) |
| Random | none |
| Calls | 0x465935; 0x44d4b6 TutorialLastMessageShowAgain; 0x456aaa BuildingProductionDialogBarShareSetFromPoint; 0x465989; 0x4659e9; 0x461e8c; 0x43a79a PanelPercentBarDrawOnDeviceContext; 0x4659a1; 0x4659cb |
| Called by | ptr in 0x457093; export @SliderWndProc$qpvuiuil |
| Data | menus_keys.json#window_procedures; strings.json#tables.code_literals |
| Tests |  |

## What it does

Window procedure of the percent bars 38 to 42 of Building Production (row = control id - 38): it paints the row's share as a percent bar with "n%", red when the row is locked and navy otherwise; a left press keeps the five shares in 0x57eb44, sets the clicked row's share from the point and sets the held flag 0x4aef8c, a move with the left button down while the flag is set sets the share again, and a release clears the flag. In the tutorial a press shows the refusal 0x44d4b6, except on row 4 at step 20 and row 1 at step 34, but still takes effect.

## How it is used

Put on the bar controls by 0x457093 with SetWindowLongA (0x45710f); exported as @SliderWndProc.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x68; push ebx; push esi; push edi     # locals: the 16-byte share_text at [ebp-0x68], the paint_record at [ebp-0x58], the client_rectangle at [ebp-0x18] ; 0x456b03-0x456b0b
u32 message = argument 2     # Windows message number ; 0x456b0c
u32 bar_window = argument 1 ; 0x456b0f
i32 row = GetWindowLongA 0x465935(bar_window, -12) - 38     # window long -12 is the control id, 38 to 42: bar row 0 to 4 ; 0x456b12-0x456b1c
if message == 0xf     # WM_PAINT ; 0x456b1f-0x456b24
    GetClientRect 0x465989(bar_window, address of client_rectangle) ; 0x456bdc-0x456be1
    u32 device_context = BeginPaint 0x4659e9(bar_window, address of paint_record)     # local [ebp-8] ; 0x456be6-0x456bf0
    if ((0x100 << row) & sx16(i16[u32[0x57eb40] building + 2])) != 0     # the row's lock bit in the building's flags ; 0x456bf3-0x456c08
        u32 color = 0x80     # red (color value 0x000080: red 128); local [ebp-4] ; 0x456c0a-0x456c11
    else
        color = 0x800000     # navy (blue 128) ; 0x456c13
    end
    call 0x461e8c(address of share_text, 0x4aeff2 "%d%%", sx8(i8[u32[0x57eb40] building + row + 0x19]))     # C runtime sprintf: the row's share as "n%" ; 0x456c1a-0x456c33
    PanelPercentBarDrawOnDeviceContext 0x43a79a(device_context, address of client_rectangle, color, sx8(i8[u32[0x57eb40] building + row + 0x19]), address of share_text) ; 0x456c36-0x456c4f
    EndPaint 0x4659a1(bar_window, address of paint_record) ; 0x456c54-0x456c59
else if message == 0x200     # WM_MOUSEMOVE (message - 0xf - 0x1f1) ; 0x456b2a-0x456b2f
    if (u8 argument 3 & 1) != 0 and u32[0x4aef8c] bar_button_held != 0     # wParam bit 0: the left button is down ; 0x456bb6-0x456bc7
        BuildingProductionDialogBarShareSetFromPoint 0x456aaa(bar_window, row, argument 4) ; 0x456bcd-0x456bd7
    end
else if message == 0x201     # WM_LBUTTONDOWN ; 0x456b35-0x456b36
    if u32[0x499c20] tutorial_runs != 0     # a refusal only shows the message again: the press still takes effect below ; 0x456b40-0x456b47
        if u32[0x499c34] tutorial_step == 20 ; 0x456b49-0x456b51
            if row != 4, TutorialLastMessageShowAgain 0x44d4b6()     # only the unit bar is called for ; 0x456b5a-0x456b64
        else if u32[0x499c34] tutorial_step == 34     # (step - 20 - 14) ; 0x456b53-0x456b56
            if row != 1, TutorialLastMessageShowAgain 0x44d4b6()     # only the second bar is called for ; 0x456b66-0x456b70
        else
            TutorialLastMessageShowAgain 0x44d4b6()     # any other step ; 0x456b58, 0x456b72
        end
    end
    i32 bar = 0 ; 0x456b77
    while bar < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x456b8c-0x456b8f
        i32[0x57eb44 + bar * 4] = sx8(i8[u32[0x57eb40] building + bar + 0x19])     # shares of bars 0 to 4 before the change: every step of the drag shares out from these ; 0x456b79-0x456b84
        bar = bar + 1 ; 0x456b8b
    end
    BuildingProductionDialogBarShareSetFromPoint 0x456aaa(bar_window, row, argument 4) ; 0x456b91-0x456b96
    u32[0x4aef8c] = 1     # bar button held: one flag for all five bars ; 0x456b9b-0x456ba5
else if message == 0x202     # WM_LBUTTONUP; any other message goes straight to the default handling (the jump at 0x456b3b) ; 0x456b38-0x456b3b
    u32[0x4aef8c] = 0     # bar button no longer held ; 0x456baa-0x456bb1
end
# every message, the ones handled above too, goes on to Windows' default handling, not to the button's own procedure
return DefWindowProcA 0x4659cb(bar_window, message, argument 3, argument 4) ; 0x456c5e-0x456c66
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x456c6b-0x456c71
```
