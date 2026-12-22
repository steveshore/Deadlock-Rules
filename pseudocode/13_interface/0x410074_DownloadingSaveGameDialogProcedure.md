# 0x410074 DownloadingSaveGameDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410074 |
| Name | DownloadingSaveGameDialogProcedure |
| Range | 0x410074-0x410148 212 sha256:e9be6cdb036524be1f9a02c293ef36718c5cf077100eb91def80cc0f748ee23b |
| System | 13 |
| File | 13_interface/0x410074_DownloadingSaveGameDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 2431 |
| Rules | UI U6.5; T8 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (the Downloading Save Game box, template 18500); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_CTLCOLORSTATIC: the device context; WM_DRAWITEM: the control id, low 16 bits; WM_COMMAND: the command id, low 16 bits); long_parameter:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control; WM_DRAWITEM: the draw-item record, + 0x18 device context, + 0x1c item rectangle) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and the drawing of control 12; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for everything else (the dialog manager's default handling) |
| Reads | 0x4dd8e0:u32 background tile bitmap; 0x470070 text '%d%%'; draw-item record + 0x18 (u32 device context), + 0x1c (the item rectangle, address passed on) |
| Writes | the 16-byte local text (ebp-0x14); GetDlgItemInt's success flag (ebp-0x4, not read) |
| Random | none |
| Calls | 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x465977; 0x461e8c; 0x43a79a PanelPercentBarDrawOnDeviceContext; 0x4659c5 |
| Called by | ptr in 0x410651; ptr in 0x410886; export @ProgressDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of the modeless Downloading Save Game box (18500, UI U6.5 .79324; the saved-game transfer of T8): WM_INITDIALOG places it (0x441339), WM_ERASEBKGND paints the tiled background (0x43b1e0), WM_CTLCOLORSTATIC returns the label brush (0x43b177), WM_DRAWITEM of control 12 draws a navy (0x800000) percent bar to the number held as the control's text (GetDlgItemInt, unsigned), labeled 'n%', and WM_COMMAND with id 2 destroys the box.

## How it is used

Opened with CreateDialogParamA (handle cell 0x4d2d10) by the sender 0x410651 at 0x410689 and by the receiver ReceiveNetworkSaveTransferStart 0x410886 at 0x410929; both set the percent with SetDlgItemInt on control 12 (0x4107bb, 0x410a16), and NetworkSaveTransferClose 0x410963 destroys the box. Exported as @ProgressDialog.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx       ; 0x410074-0x41007a
u32 message = argument 2     # Windows message number         ; 0x41007b
if message > 0x110 (signed)                                  ; 0x41007e-0x410083
    if message == 0x111     # WM_COMMAND                     ; 0x410096-0x41009b
        if trunc16(u16 argument 3 - 2) == 0     # command id 2 (the low 16 bits of the wParam) ; 0x41012d-0x410135
            DestroyWindow 0x4659c5(argument 1)     # closes the box ; 0x410137-0x41013a
        end
        # then returns 0 below
    else if message == 0x138     # WM_CTLCOLORSTATIC (message - 0x111 - 0x27); any other message above 0x110 returns 0 below ; 0x4100a1-0x4100a6
        return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0])     # device context, control, 0x4dd8e0 background tile bitmap; returns the brush; jumps to the frame exit ; 0x4100cc-0x4100dd
    end
    # any other message above 0x110 returns 0 below
else if message == 0x110     # WM_INITDIALOG                 ; 0x410085
    DialogPlaceCenteredUpperThird 0x441339(argument 1)       ; 0x4100ab-0x4100ae
    return 1     # jumps to the frame exit                   ; 0x4100b3-0x4100b8
else if message == 0x14     # WM_ERASEBKGND (message - 0x14) ; 0x410087-0x41008a
    DialogBackgroundErase 0x43b1e0(argument 1)               ; 0x4100bd-0x4100c0
    return 1     # jumps to the frame exit                   ; 0x4100c5-0x4100ca
else if message == 0x2b     # WM_DRAWITEM (message - 0x14 - 0x17); any other message returns 0 below ; 0x41008c-0x410091
    if u16 argument 3 == 0xc     # control 12, the progress bar ; 0x4100df-0x4100e4
        # local_0x4 receives GetDlgItemInt's success flag (not read), local_0x14 is the 16-byte text
        u32 percent = GetDlgItemInt 0x465977(argument 1, 0xc, address of local_0x4, 0)     # the bar's text read as an unsigned number: the percent set by the sender or receiver ; 0x4100e6-0x4100f6
        call 0x461e8c(address of local_0x14, 0x470070 "%d%%", percent)     # C runtime sprintf: the text "n%"; cdecl, caller removes 12 bytes ; 0x4100f8-0x410107
        # argument 4 is the draw-item record: + 0x18 device context, + 0x1c item rectangle
        PanelPercentBarDrawOnDeviceContext 0x43a79a(u32[argument 4 + 0x18], argument 4 + 0x1c, 0x800000, percent, address of local_0x14)     # a navy (color 0x800000) bar to the percent, labeled "n%" ; 0x41010a-0x410121
        return 1     # jumps to the frame exit               ; 0x410126-0x41012b
    end
end
return 0                                                     ; 0x41013f
frame pop ebx; mov esp, ebp; pop ebp; ret 0x10               ; 0x410141-0x410145
```
