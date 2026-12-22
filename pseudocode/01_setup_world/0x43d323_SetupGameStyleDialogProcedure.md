# 0x43d323 SetupGameStyleDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d323 |
| Name | SetupGameStyleDialogProcedure |
| Range | 0x43d323-0x43d3c2 159 sha256:b94f53954b665c86466b3afb34769a125ad2f3cdfbf0de7298e6e7ba82eaab7d |
| System | 1 |
| File | 01_setup_world/0x43d323_SetupGameStyleDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1311 |
| Rules | F29.3; UI U6.6 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Game Style dialog 8950); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_DRAWITEM; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_COMMAND and every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481b0c:address picture record drawn in owner-drawn control 7 (the address is used as a number); lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | none |
| Random | none |
| Calls | 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl; 0x4659a7 |
| Called by | ptr in 0x43d3c2; export @GameStyleDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Game Style (8950, F29.3, UI U6.6): WM_INITDIALOG places the dialog (0x441339), WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORSTATIC tiles the control and returns its brush (0x43b177), WM_DRAWITEM draws picture 0x481b0c (0x43acea), and WM_COMMAND ends the dialog with the control id for Cancel (2), Single Player (10), Multi-player (11) and E-mail (12); Advice (9) and every other id do nothing.

## How it is used

Passed to DialogBoxParamA by SetupGameStyleDialogRun 0x43d3c2 (setup state 3), which no launch reaches (UI U6.6).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x43d323-0x43d324
u32 message = argument 2                                         ; 0x43d326
# the message is matched by compares and subtractions: 0x110, 0x14, 0x2b, 0x111, 0x138
if message > 0x110 (signed), go to above_init_dialog            ; 0x43d329-0x43d32e
if message == 0x110, go to init_dialog     # WM_INITDIALOG      ; 0x43d330
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x43d332-0x43d335
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x43d337-0x43d33a
go to not_handled                                                ; 0x43d33c
above_init_dialog: if message - 0x111 == 0, go to command     # WM_COMMAND ; 0x43d33e-0x43d343
if message - 0x111 - 0x27 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x43d345-0x43d348
go to not_handled                                                ; 0x43d34a

# WM_INITDIALOG: place the dialog
init_dialog: DialogPlaceCenteredUpperThird 0x441339(argument 1 dialog)     # centered across, a third down the screen ; 0x43d34c-0x43d34f
return 1                                                         ; 0x43d354-0x43d359

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x43d35b-0x43d35e
return 1                                                         ; 0x43d363-0x43d368

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x43d36a-0x43d376
return brush                                                     ; 0x43d37b

# WM_DRAWITEM: draw the picture of owner-drawn control 7 (argument 4 points to the DRAWITEMSTRUCT)
draw_item: PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481b0c picture_record)     # argument 4 is read again for each field ; 0x43d37d-0x43d38e
return 1                                                         ; 0x43d393-0x43d398

# WM_COMMAND: Cancel (2), Single Player (10), Multi-player (11) and E-mail (12) end the dialog with the control id; Advice (9) has no case
command: u16 control = u16 argument 3     # low 16 bits of wParam: the control id ; 0x43d39a
if trunc16(control - 2) == 0, go to end_dialog     # Cancel      ; 0x43d39e-0x43d3a2
if trunc16(control - 10) < 3 (unsigned), go to end_dialog     # control ids 10 to 12; the - 8 works on all 32 bits, the - 3 and its borrow on the low 16 ; 0x43d3a4-0x43d3ab
go to not_handled                                                ; 0x43d3ad
end_dialog: EndDialog 0x4659a7(argument 1 dialog, zx16(u16 argument 3) control id) ; 0x43d3af-0x43d3b7
not_handled: return 0                                            ; 0x43d3bc
frame pop ebp; ret 0x10                                          ; 0x43d3be-0x43d3bf
```
