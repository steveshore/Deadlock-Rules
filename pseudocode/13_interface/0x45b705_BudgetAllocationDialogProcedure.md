# 0x45b705 BudgetAllocationDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b705 |
| Name | BudgetAllocationDialogProcedure |
| Range | 0x45b705-0x45b76a 101 sha256:46e61964debf65c6b727252ad8fefe3fe94a0f51e3c2b4680aae0c27eef36475 |
| System | 13 |
| File | 13_interface/0x45b705_BudgetAllocationDialogProcedure.md |
| Status | written |
| Build order | 3 |
| Tracker | 1982 |
| Rules | F37.9 |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the Budget Allocation dialog 14200); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: the command value, control id in the low 16 bits; WM_CTLCOLORSTATIC: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC: the control window) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_COMMAND (every control); the brush from 0x43b177 for WM_CTLCOLORSTATIC; 0 for every other message |
| Reads | 0x4dd8e0:u32 background tile bitmap (128 x 64) |
| Writes | none |
| Random | none |
| Calls | 0x45b6d8 BudgetAllocationDialogInitialize; 0x43b1e0 DialogBackgroundErase; 0x43b177 DialogLabelBackgroundBrushChoose; 0x45b6e7 BudgetAllocationDialogCommand |
| Called by | ptr in 0x43362a; export @NullDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of Budget Allocation (14200, F37.9): WM_INITDIALOG only centers the dialog (0x45b6d8), WM_ERASEBKGND tiles the background (0x43b1e0), WM_CTLCOLORSTATIC tiles the control and returns its brush (0x43b177), and WM_COMMAND closes the dialog for OK (1) and Cancel (2) (0x45b6e7); nothing is read or changed.

## How it is used

Passed to DialogBoxParamA by BudgetAllocationDialogOpen 0x43362a (command 352, which nothing sends, so the dialog never opens in play; exported as @NullDialog).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45b705-0x45b706
u32 message = argument 2                                         ; 0x45b708
# the message is matched by subtractions: 0x14, 0x110, 0x111, 0x138
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x45b70b-0x45b70e
if message - 0x14 - 0xfc == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x45b710-0x45b715
if message - 0x110 - 1 == 0, go to command     # 0x111 WM_COMMAND ; 0x45b717-0x45b718
if message - 0x111 - 0x27 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x45b71a-0x45b71d
go to not_handled                                                ; 0x45b71f

# WM_INITDIALOG: center the dialog
init_dialog: BudgetAllocationDialogInitialize 0x45b6d8(argument 1 dialog) ; 0x45b721-0x45b724
return 1                                                         ; 0x45b729-0x45b72e

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(argument 1 dialog) ; 0x45b730-0x45b733
return 1                                                         ; 0x45b738-0x45b73d

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x45b73f-0x45b74b
return brush                                                     ; 0x45b750

# WM_COMMAND: OK (1) and Cancel (2) close the dialog; 1 is returned for every control
command: BudgetAllocationDialogCommand 0x45b6e7(argument 1 dialog, argument 3 command_word) ; 0x45b752-0x45b758
return 1                                                         ; 0x45b75d-0x45b762

not_handled: return 0                                            ; 0x45b764
frame pop ebp; ret 0x10     # returns eax                        ; 0x45b766-0x45b767
```
