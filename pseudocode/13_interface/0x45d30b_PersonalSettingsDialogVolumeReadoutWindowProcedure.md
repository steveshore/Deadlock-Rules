# 0x45d30b PersonalSettingsDialogVolumeReadoutWindowProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45d30b |
| Name | PersonalSettingsDialogVolumeReadoutWindowProcedure |
| Range | 0x45d30b-0x45d3e9 222 sha256:2226922207c583ae88920cea9852d8133059f59332ae9e845716b3374182f50a |
| System | 13 |
| File | 13_interface/0x45d30b_PersonalSettingsDialogVolumeReadoutWindowProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 2022 |
| Rules | F37.10; UI U3 |
| Arguments | stdcall ret 0x10; window:ptr@[ebp+8] (the volume readout control, 29 music or 30 sound effects of dialog 13100); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (bit 0 MK_LBUTTON read for WM_MOUSEMOVE as u8; passed on to DefWindowProcA); long_parameter:u32@[ebp+0x14] (for the mouse messages the position in the control, passed to 0x45d274; passed on to DefWindowProcA) |
| Returns | i32@eax the result of DefWindowProcA, for every message |
| Reads | 0x47fb3c:u32 music volume (0 to 127; for control 29); 0x47fb40:u32 sound effects volume (0 to 127; for any other control); 0x4af3ac text '%d%%' |
| Writes | the 16-byte local text (ebp-0x6c) and rectangle (ebp-0x5c); the volumes only through 0x45d274 |
| Random | none |
| Calls | 0x465935; 0x45d274 PersonalSettingsDialogVolumeReadoutClick; 0x465989; 0x4659e9; 0x461e8c; 0x43a79a PanelPercentBarDrawOnDeviceContext; 0x4659a1; 0x4659cb |
| Called by | ptr in 0x45d3e9; export @VolumeWndProc$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Window procedure put on the two volume readouts of Personal Settings (spec F37.10 .409912): WM_PAINT (0xf) draws a navy (color 0x800000) percent bar over the client area to volume x 100 / 127 (product signed, division signed and rounded toward zero), labeled 'n%', with the music volume for control 29 and the sound effects volume for any other; WM_LBUTTONDOWN (0x201), and WM_MOUSEMOVE (0x200) with the left button held, set the volume from the x position (PersonalSettingsDialogVolumeReadoutClick 0x45d274). Every message, the handled ones included, then goes to DefWindowProcA, whose result is returned.

## How it is used

Put on controls 30 and 29 by the dialog's initialization 0x45d3e9 (SetWindowLongA index -4 at 0x45d400 and 0x45d415); exported as @VolumeWndProc.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x6c; push ebx; push esi; push edi ; 0x45d30b-0x45d313
u32 long_parameter = argument 4     # for the mouse messages the position in the readout (x in the low 16 bits) ; 0x45d314
u32 message = argument 2     # Windows message number         ; 0x45d317
ptr window = argument 1     # the volume readout control      ; 0x45d31a
i32 control_id = GetWindowLongA 0x465935(window, -12)     # -12: the control's id, 29 music or 30 sound effects; kept in local_0x8 ; 0x45d31d-0x45d325
u32 test = message                                           ; 0x45d328
if message == 0xf     # WM_PAINT                             ; 0x45d32a-0x45d32d
    # local_0x5c is the 16-byte rectangle (left, top, right, bottom), local_0x4c the 64-byte paint record, local_0x6c the 16-byte text
    GetClientRect 0x465989(window, address of local_0x5c)     # rectangle = the client area ; 0x45d35c-0x45d361
    ptr device_context = BeginPaint 0x4659e9(window, address of local_0x4c)     # kept in local_0x4 ; 0x45d366-0x45d370
    if control_id == 0x1d     # control 29: the music readout ; 0x45d373-0x45d377
        i32 percent = (u32[0x47fb3c] * 0x64) / 0x7f     # music volume 0 to 127 shown as 0 to 100; product signed, low 32 bits kept; division signed, rounds toward zero; kept in local_0xc ; 0x45d379-0x45d38b
    else
        percent = (u32[0x47fb40] * 0x64) / 0x7f     # any other readout: sound effects volume 0 to 127 shown as 0 to 100; same arithmetic ; 0x45d38d-0x45d39c
    end
    call 0x461e8c(address of local_0x6c, 0x4af3ac "%d%%", percent)     # C runtime sprintf: the text "n%"; cdecl, caller removes 12 bytes ; 0x45d39f-0x45d3b0
    PanelPercentBarDrawOnDeviceContext 0x43a79a(device_context, address of local_0x5c, 0x800000, percent, address of local_0x6c)     # a navy (color 0x800000) bar to the percent, labeled "n%" ; 0x45d3b3-0x45d3c6
    EndPaint 0x4659a1(window, address of local_0x4c)         ; 0x45d3cb-0x45d3d0
    # then on to DefWindowProcA below, like every other message
else if message == 0x200     # WM_MOUSEMOVE (test = message - 0xf - 0x1f1) ; 0x45d32f-0x45d334
    if (u8 argument 3 & 1) != 0     # wParam bit 0 (MK_LBUTTON): moved with the left button held ; 0x45d349-0x45d34d
        PersonalSettingsDialogVolumeReadoutClick 0x45d274(window, long_parameter)     # sets the volume from the x position ; 0x45d353-0x45d35a
    end
else if message == 0x201     # WM_LBUTTONDOWN (test - 1); any other message goes straight to DefWindowProcA below ; 0x45d336-0x45d337
    PersonalSettingsDialogVolumeReadoutClick 0x45d274(window, long_parameter)     # sets the volume from the x position ; 0x45d33d-0x45d344
end
return DefWindowProcA 0x4659cb(window, message, argument 3, long_parameter)     # every message, the handled ones included ; 0x45d3d5-0x45d3db
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x10 ; 0x45d3e0-0x45d3e6
```
