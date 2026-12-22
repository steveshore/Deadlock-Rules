# 0x41d5d4 ComputerTaskForcesDebugDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d5d4 |
| Name | ComputerTaskForcesDebugDialogProcedure |
| Range | 0x41d5d4-0x41d63c 104 sha256:33c3d2d8b34852fb850cb9e7562f04f166c950888da717d7c9341b9b3a77f451 |
| System | 13 |
| File | 13_interface/0x41d5d4_ComputerTaskForcesDebugDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 663 |
| Rules | UI U6.6 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window of dialog 9050 AI Task Forces); message:u32@[ebp+0xc] (Windows message number); word_parameter:u32@[ebp+0x10] (WM_COMMAND: the control id, low 16 bits; WM_CTLCOLORSTATIC: the device context); long_parameter:u32@[ebp+0x14] (WM_INITDIALOG: the start value; WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and every WM_COMMAND; the brush of 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap |
| Writes | none |
| Random | none |
| Calls | 0x41d54e ComputerTaskForcesDebugDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x41d566 ComputerTaskForcesDebugDialogCommand |
| Called by | ptr in 0x41d63c; export @TaskForceDialog$qpvuiuil |
| Data | dialogs.json#dialogs.9050 |
| Tests |  |

## What it does

Dialog procedure of 9050 AI Task Forces (debug): runs the initialization 0x41d54e on opening, paints the tiled background and labels, and passes every command to 0x41d566.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x41d5d4-0x41d5d5
u32 message = argument 2     # Windows message number        ; 0x41d5d7
if message == 0x14     # WM_ERASEBKGND                       ; 0x41d5da-0x41d5dd
    DialogBackgroundErase 0x43b1e0(argument 1)               ; 0x41d602-0x41d605
    return 1     # jumps to the frame exit                   ; 0x41d60a-0x41d60f
else if message == 0x110     # WM_INITDIALOG (message - 0x14 - 0xfc) ; 0x41d5df-0x41d5e4
    ComputerTaskForcesDebugDialogInitialize 0x41d54e(argument 1, argument 4) ; 0x41d5f0-0x41d5f6
    return 1     # jumps to the frame exit                   ; 0x41d5fb-0x41d600
else if message == 0x111     # WM_COMMAND (one more)         ; 0x41d5e6-0x41d5e7
    ComputerTaskForcesDebugDialogCommand 0x41d566(argument 1, argument 3) ; 0x41d624-0x41d62a
    return 1     # for every command; jumps to the frame exit ; 0x41d62f-0x41d634
else if message == 0x138     # WM_CTLCOLORSTATIC (0x27 more) ; 0x41d5e9-0x41d5ec
    return DialogLabelBackgroundBrushChoose 0x43b177(argument 3, argument 4, u32[0x4dd8e0] background_tile_bitmap)     # device context, control window; returns the brush; jumps to the frame exit ; 0x41d611-0x41d622
end
return 0     # any other message                             ; 0x41d5ee, 0x41d636
frame pop ebp; ret 0x10                                      ; 0x41d638-0x41d639
```
