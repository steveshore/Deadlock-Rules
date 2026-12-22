# 0x45a4ed SaveGamePromptDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a4ed |
| Name | SaveGamePromptDialogProcedure |
| Range | 0x45a4ed-0x45a575 136 sha256:b097ebd7bb8b6ade3caedf643776efe3e8d05f139e9e8857183b310d8c6bfb61 |
| System | 13 |
| File | 13_interface/0x45a4ed_SaveGamePromptDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1965 |
| Rules | F37.1 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Save Game prompt dialog 10500); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLOR messages: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLOR messages: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_DRAWITEM; the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for WM_COMMAND and every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64); 0x481b1c:address picture record drawn in owner-drawn control 7, frame 4 of table 0x481adc (the address is used as a number); lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | none |
| Random | none |
| Calls | 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl; 0x4659a7 |
| Called by | ptr in 0x435c8f; ptr in 0x44214a; ptr in 0x4443b5; ptr in 0x444b09; export @AreYouSureDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of the Save Game prompt (10500, exported as AreYouSureDialog; UI mghqw6rscwp.17837): WM_INITDIALOG places the dialog (0x441339), WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORSTATIC tiles the control and returns its brush (0x43b177), WM_DRAWITEM draws picture 0x481b1c (0x43acea), and every WM_COMMAND ends the dialog with the whole wParam: Yes 1, No 7, Cancel 2 (also Esc and the close box).

## How it is used

Passed to DialogBoxParamA by New Game 0x435c8f and Load Game in the command switch 0x444b09 (both go on after No or a successful Yes and stop on any other result), and by the Re-synching box's Quit Game 0x44214a and the window close 0x4443b5 (both stay only on Cancel or a failed save; any other result goes on).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45a4ed-0x45a4ee
u32 message = argument 2                                         ; 0x45a4f0
# the message is matched by compares and subtractions: 0x110, 0x14, 0x2b, 0x111, 0x138
if message > 0x110 (signed), go to above_init_dialog            ; 0x45a4f3-0x45a4f8
if message == 0x110, go to init_dialog     # WM_INITDIALOG      ; 0x45a4fa
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x45a4fc-0x45a4ff
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x45a501-0x45a504
go to not_handled                                                ; 0x45a506
above_init_dialog: if message - 0x111 == 0, go to command     # WM_COMMAND ; 0x45a508-0x45a50d
if message - 0x111 - 0x27 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x45a50f-0x45a512
go to not_handled                                                ; 0x45a514

# WM_INITDIALOG: place the dialog
init_dialog: DialogPlaceCenteredUpperThird 0x441339(argument 1 dialog)     # centered across, a third down the screen ; 0x45a516-0x45a519
return 1                                                         ; 0x45a51e-0x45a523

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x45a525-0x45a528
return 1                                                         ; 0x45a52d-0x45a532

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45a534-0x45a540
return brush                                                     ; 0x45a545

# WM_DRAWITEM: draw the picture of owner-drawn control 7 (argument 4 points to the DRAWITEMSTRUCT)
draw_item: PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x481b1c picture_record)     # frame 4 of table 0x481adc; argument 4 is read again for each field ; 0x45a547-0x45a558
return 1                                                         ; 0x45a55d-0x45a562

# WM_COMMAND: every command ends the dialog with the whole wParam: Yes 1, No 7, Cancel 2 (the upper 16 bits, the notification code, is 0 for a button click)
command: EndDialog 0x4659a7(argument 1 dialog, argument 3 wParam) ; 0x45a564-0x45a56a
not_handled: return 0                                            ; 0x45a56f
frame pop ebp; ret 0x10                                          ; 0x45a571-0x45a572
```
