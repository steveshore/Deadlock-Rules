# 0x457b5c WorldBuildingProgressDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x457b5c |
| Name | WorldBuildingProgressDialogProcedure |
| Range | 0x457b5c-0x457cfd 417 sha256:7345ca8f25babdc9bc0a3909354beff9b496735eebfa541fc5f5bdc52d42889a |
| System | 13 |
| File | 13_interface/0x457b5c_WorldBuildingProgressDialogProcedure.md |
| Status | written |
| Build order | 9 |
| Tracker | 2432 |
| Rules | F18.2; UI U6.1 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Approaching Gallius IV box, template 9850); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_CTLCOLORSTATIC: the device context; WM_DRAWITEM: the control id, low 16 bits; WM_COMMAND: the command id, low 16 bits); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record, + 0x18 device context, + 0x1c item rectangle) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and the drawing of control 12; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for everything else, Cancel included (the dialog manager's default handling) |
| Reads | 0x499c20:u32 tutorial runs; 0x4b4cac:u32 MPLAYER mode; 0x4dd8e0:u32 background tile bitmap; 0x484f70 + 16 x i:i16 frame widths of the frame list 0x484f6c (Approaching Gallius IV picture, 2 frames of 122 x 204; a width of 0 ends it); 0x4af4f0-0x4af6f0:u32 world-building colors, 128 entries (copied by 0x45f2dc); 0x4af008 text 'MISC\START.SMK'; 0x4af017 text ' ' (a single space); 0x4af019 text '%d%%'; the client rectangle's right edge (ebp-0x1c, from GetClientRect); draw-item record + 0x18 (u32 device context), + 0x1c (the item rectangle, address passed on) |
| Writes | 0x4afc30-0x4afe30:u32 live palette entries 16 to 143 (0x4afbf0 + 4 x 16, 512 bytes, copied by 0x45f2dc); 0x4a75cc:u32 movie repeat count (0, when START.SMK opened); 0x4dd918:u32 quit flag (1 on Cancel); the client rectangle (ebp-0x24, 16 bytes, by GetClientRect); the 16-byte local text (ebp-0x14); GetDlgItemInt's success flag (ebp-0x4, not read) |
| Random | none |
| Calls | 0x45f2dc; 0x465a61; 0x4540fe MovieInDialogControlPlay; 0x454266 VideoTick; 0x4659c5; 0x465989; 0x43c940 StillPictureWindowMake; 0x4111fc WorldBuildingProgressDialogMplayerCancelRemove; 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465977; 0x461e8c; 0x43a79a PanelPercentBarDrawOnDeviceContext |
| Called by | ptr in 0x438579; ptr in 0x439737; export @BuildWorldDialog$qpvuiuil |
| Data | dialogs.json; palette.csv; sprite_groups.json; audio_video.json#tables.video_calls; audio_video.json#tables.video_rules |
| Tests |  |

## What it does

Dialog procedure of the modeless Approaching Gallius IV box (9850): WM_INITDIALOG copies the 128 world-building colors into live palette entries 16 to 143, plays MISC\START.SMK once in control 7 (not in the tutorial), or else destroys control 7 and puts the two-strip still picture (0x484f6c, 244 x 204) centered across the box at y 20, takes off the system menu and Cancel under MPLAYER (0x4111fc) and places the box (0x441339); WM_ERASEBKGND paints the tiled background, WM_CTLCOLORSTATIC returns the label brush, WM_DRAWITEM of control 12 draws a navy (0x800000) percent bar to the number held as the control's text, labeled 'n%', and WM_COMMAND id 2 (Cancel) sets the quit flag 0x4dd918 and destroys the box.

## How it is used

Made with CreateDialogParamA (handle cell 0x4d2d10, parent the main window) by the world build 0x439737 WorldBuild at 0x439762 for a new game, and by 0x438579 SavedGameFileRead at 0x438742 when a loaded game's world settings differ, before the world picture 0x43f115 is made again; both then set the bar (control 12) and the text line (control 8), keep the movie running through 0x454266 and destroy the box at the end; the quit flag set by Cancel stops the build or the picture at their next test. Exported as @BuildWorldDialog. No random draw, itself or through its callees.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x24; push ebx       ; 0x457b5c-0x457b62
ptr dialog = argument 1     # the Approaching Gallius IV box, template 9850 ; 0x457b63
u32 message = argument 2     # Windows message number         ; 0x457b66
if message > 0x110 (signed)                                  ; 0x457b69-0x457b6e
    if message == 0x111     # WM_COMMAND (message - 0x111)   ; 0x457b89-0x457b8e
        if trunc16(u16 argument 3 - 2) == 0     # command id 2, Cancel or the close box (the low 16 bits of the wParam) ; 0x457cda-0x457ce2
            u32[0x4dd918] = 1     # 0x4dd918 quit flag: the world build or the world picture stops at its next test ; 0x457ce4
            DestroyWindow 0x4659c5(dialog)     # closes the box; the handle cell 0x4d2d10 is left as it is ; 0x457cee-0x457cef
        end
        # then returns 0 below
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27) ; 0x457b94-0x457b97
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush; jumps to the frame exit ; 0x457c7b-0x457c8c
    end
    # any other message above 0x110 returns 0 below          ; 0x457b9d
else if message == 0x110     # WM_INITDIALOG                 ; 0x457b70
    # the C runtime copy 0x45f2dc(destination, source, bytes) (memcpy); cdecl, the caller removes its 3 arguments
    call 0x45f2dc(0x4afc30, 0x4af4f0, 0x200)     # 0x4af4f0 world-building colors, 128 entries, into 0x4afc30 live palette entries 16 to 143 (0x4afbf0 + 4 x 16); no palette refresh here ; 0x457ba2-0x457bb6
    if u32[0x499c20] == 0     # 0x499c20 tutorial runs: not in the tutorial ; 0x457bb9-0x457bc0
        i32 movie_opened = MovieInDialogControlPlay 0x4540fe(0x4af008 "MISC\START.SMK", GetDlgItem 0x465a61(dialog, 7), dialog, 0)     # the movie in control 7, not a pop-up ; 0x457bc2-0x457bd3
        if movie_opened != 0                                 ; 0x457bd8-0x457bda
            u32[0x4a75cc] = 0     # 0x4a75cc movie repeat count: plays once and stays on its last frame ; 0x457bdc-0x457bde
            VideoTick 0x454266()     # steps the movie's first frames ; 0x457be3
            go to after_picture                              ; 0x457be8
        end
    end
    # in the tutorial, or when the movie did not open: the still picture in place of control 7
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 7))   ; 0x457bea-0x457bf3
    # local_0x24 is the client rectangle: left, top, right (local_0x1c), bottom
    GetClientRect 0x465989(dialog, address of local_0x24)    ; 0x457bf8-0x457bfd
    i32 widths_sum = 0                                       ; 0x457c02
    i32 frame_index = 0                                      ; 0x457c04
    while u16[0x484f70 + (frame_index << 4)] != 0     # 0x484f6c frame list of the Approaching Gallius IV picture (16-byte records, + 4 width; a width of 0 ends it); tested first ; 0x457c06, 0x457c17-0x457c24
        widths_sum = widths_sum + sx16(i16[0x484f70 + (frame_index << 4)])     # the frame's width ; 0x457c08-0x457c14
        frame_index = frame_index + 1                        ; 0x457c16
    end
    i32 picture_x = (i32 local_0x1c - widths_sum) / 2     # client width less the picture width; sar, then the carry added when negative: rounds toward zero ; 0x457c26-0x457c2f
    StillPictureWindowMake 0x43c940(dialog, picture_x, 0x14, widths_sum, 0x484f6c, 0x4afc70, 0x20, 0xa, 0x4af017 " ")     # centered across the box at y 20; colors from live entries 32 to 41 themselves (0x4afc70); text a single space ; 0x457c32-0x457c4a
    after_picture: if u32[0x4b4cac] != 0     # 0x4b4cac MPLAYER mode ; 0x457c4f-0x457c56
        WorldBuildingProgressDialogMplayerCancelRemove 0x4111fc(dialog)     # no system menu, no Cancel ; 0x457c58-0x457c59
    end
    DialogPlaceCenteredUpperThird 0x441339(dialog)           ; 0x457c5e-0x457c5f
    return 1     # jumps to the frame exit                   ; 0x457c64-0x457c69
else if message == 0x14     # WM_ERASEBKGND (message - 0x14) ; 0x457b72-0x457b75
    DialogBackgroundErase 0x43b1e0(dialog)                   ; 0x457c6e-0x457c6f
    return 1     # jumps to the frame exit                   ; 0x457c74-0x457c79
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); any other message returns 0 below ; 0x457b7b-0x457b7e, 0x457b84
    if u16 argument 3 == 0xc     # control 12, the progress bar ; 0x457c8e-0x457c93
        # local_0x4 receives GetDlgItemInt's success flag (not read), local_0x14 is the 16-byte text
        u32 percent = GetDlgItemInt 0x465977(dialog, 0xc, address of local_0x4, 0)     # the bar's text read as an unsigned number: the percent set by the world build or the world picture ; 0x457c95-0x457ca3
        call 0x461e8c(address of local_0x14, 0x4af019 "%d%%", percent)     # C runtime sprintf: the text "n%"; cdecl, caller removes 12 bytes ; 0x457ca5-0x457cb4
        # argument 4 is the draw-item record: + 0x18 device context, + 0x1c item rectangle
        PanelPercentBarDrawOnDeviceContext 0x43a79a(u32[argument 4 + 0x18], argument 4 + 0x1c, 0x800000, percent, address of local_0x14)     # a navy (color 0x800000) bar to the percent, labeled "n%" ; 0x457cb7-0x457cce
        return 1     # jumps to the frame exit               ; 0x457cd3-0x457cd8
    end
end
return 0                                                     ; 0x457cf4
frame pop ebx; mov esp, ebp; pop ebp; ret 0x10               ; 0x457cf6-0x457cfa
```
