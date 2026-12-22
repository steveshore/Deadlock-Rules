# 0x43d678 SetupPlanetTypeDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43d678 |
| Name | SetupPlanetTypeDialogProcedure |
| Range | 0x43d678-0x43d7fc 388 sha256:e7d94f8d2d57630790faf5ba40066f1ad6381f2ef65f31d69e111c8ca3af5a2e |
| System | 13 |
| File | 13_interface/0x43d678_SetupPlanetTypeDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 1319 |
| Rules | F18.1; Assets: Planet paintings (.270416) |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of dialog 9700 Planet Type); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLORSTATIC and WM_CTLCOLORBTN: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 1 for WM_INITDIALOG, WM_ERASEBKGND and WM_DRAWITEM; the brush from 0x43b177 for WM_CTLCOLORSTATIC and from 0x43b1b7 for WM_CTLCOLORBTN; 0 for WM_COMMAND and every other message |
| Reads | 0x479338:u32 version limits routine (called with key 2: the number of Planet Types offered, 5 in the full version 0x42fdf4, 2 in the limited one 0x42fd99); 0x47f3c4:i32 Planet Type selection (0 Small, 1 Medium, 2 Large, 3 Huge, 4 Custom; its address is also used as a number); 0x47fa80:u32 Small Spr. flag (small sprites); 0x484a8c:address Planet Type paintings, Earth like list (5 frame records of 16 bytes, 148 x 148; the address is used as a number); 0x4dd8e0:u32 background tile bitmap (128 x 64); lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | 0x47f3c4:i32 Planet Type selection (held to the version limit on WM_INITDIALOG; set to 0 to 4 by radio buttons 21 to 25) |
| Random | none |
| Calls | 0x43b1e0 DialogBackgroundErase; 0x43b1b7 DialogButtonBackgroundBrushChoose; 0x43b177 DialogLabelBackgroundBrushChoose; 0x43acea PaintingDrawInOwnerDrawnControl; indirect@0x43d73f; indirect@0x43d765; 0x465a61; 0x4659ad; 0x4659d7; 0x441339 DialogPlaceCenteredUpperThird; 0x4659a7; 0x465929 |
| Called by | ptr in 0x43d7fc; export @PlanetSizeDialog$qpvuiuil |
| Data | dialogs.json; sprite_groups.json |
| Tests |  |

## What it does

The dialog procedure of dialog 9700 Planet Type (F18.1): on WM_INITDIALOG it holds the selection to the smaller of itself and version key 2, disables radio buttons 21 + key 2 to 25 (none in the full version), checks the selection's radio button and places the dialog a third down the screen; a radio button 21 to 25 sets the selection to 0 Small to 4 Custom and redraws picture control 7, which shows painting selection of the Earth like list 0x484a8c (painting 0 with Small Spr. on); OK (1) and Cancel, the close box or Esc (2) end the dialog with the control id.

## How it is used

Run only by SetupPlanetTypeDialogRun 0x43d7fc (setup state 9) through DialogBoxParamA, which then applies the chosen preset or opens World Creation.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi     # push ecx makes the 4-byte local planet_type_limit at ebp - 4 ; 0x43d678-0x43d67d
ptr dialog = argument 1                                          ; 0x43d67e
u32 message = argument 2                                         ; 0x43d681
# the message is matched by compares and subtractions: 0x111, 0x14, 0x2b, 0x110, 0x135, 0x138
if message > 0x111 (signed), go to above_command                 ; 0x43d684-0x43d689
if message == 0x111, go to command     # WM_COMMAND              ; 0x43d68b
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x43d691-0x43d694
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x43d696-0x43d699
if message - 0x14 - 0x17 - 0xe5 == 0, go to init_dialog     # 0x110 WM_INITDIALOG ; 0x43d69b-0x43d6a0
go to not_handled                                                ; 0x43d6a6
above_command: if message - 0x135 == 0, go to button_color     # WM_CTLCOLORBTN ; 0x43d6ab-0x43d6b0
if message - 0x135 - 3 == 0, go to static_color     # 0x138 WM_CTLCOLORSTATIC ; 0x43d6b2-0x43d6b5
go to not_handled                                                ; 0x43d6b7

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(dialog)        ; 0x43d6bc-0x43d6bd
return 1                                                         ; 0x43d6c2-0x43d6c7

# WM_CTLCOLORBTN: the radio buttons (ids above 9) get the patterned brush, OK and Cancel 0
button_color: i32 button_brush = DialogButtonBackgroundBrushChoose 0x43b1b7(argument 3 device_context, argument 4 control) ; 0x43d6cc-0x43d6d2
return button_brush                                              ; 0x43d6d7

# WM_CTLCOLORSTATIC: tile the control and give its brush
static_color: i32 brush = DialogLabelBackgroundBrushChoose 0x43b177(argument 3 device_context, argument 4 control, u32[0x4dd8e0] background_tile_bitmap) ; 0x43d6dc-0x43d6e8
return brush                                                     ; 0x43d6ed

# WM_DRAWITEM: the selected Planet Type's painting in owner-drawn control 7 (argument 4 points to the DRAWITEMSTRUCT; the control id is not tested)
draw_item: if u32[0x47fa80] small_sprites_flag == 0             ; 0x43d6f2-0x43d6f9
{
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x484a8c + u32[0x47f3c4] planet_type_selection * 16)     # painting 0 Small to 4 Custom of the Earth like list; the shift by 4 wraps; argument 4 is read again for each field ; 0x43d6fb-0x43d71b
}
else
{
    PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, 0x484a8c)     # Small Spr. on: always painting 0 (Small) ; 0x43d71d-0x43d72e
}
return 1                                                         ; 0x43d733-0x43d738

# WM_INITDIALOG: hold the selection to the version's limit, disable the types above it, check the selection's radio button and place the dialog
init_dialog: i32 planet_type_limit = call through u32[0x479338](2)     # version limits routine, key 2 (stdcall ret 4): 5 in the full version, 2 in the limited one ; 0x43d73d-0x43d745
ptr smaller = address of planet_type_limit     # the local       ; 0x43d759
if i32[0x47f3c4] planet_type_selection < planet_type_limit (signed), smaller = 0x47f3c4 (the selection itself) ; 0x43d748-0x43d757
u32[0x47f3c4] planet_type_selection = u32[smaller]     # the smaller of the selection and the limit: the limit itself, not the limit - 1 ; 0x43d75c-0x43d75e
i32 control = call through u32[0x479338](2) + 0x15     # version limits routine, key 2 again: the first radio button to disable ; 0x43d763-0x43d76d
while control <= 0x19 (signed)     # radio buttons 21 + limit to 25; none in the full version ; 0x43d770-0x43d773, 0x43d785-0x43d788
{
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, control), 0)     # disable ; 0x43d775-0x43d77f
    control = control + 1                                        ; 0x43d784
}
CheckRadioButton 0x4659d7(dialog, 0x15, 0x19, u32[0x47f3c4] planet_type_selection + 0x15)     # radio buttons 21 Small to 25 Custom ; 0x43d78a-0x43d798
DialogPlaceCenteredUpperThird 0x441339(dialog)     # centered across, a third down the screen ; 0x43d79d-0x43d79e
return 1     # Windows sets the focus to the first control       ; 0x43d7a3-0x43d7a8

# WM_COMMAND: OK (1) and Cancel, the close box or Esc (2) end the dialog with the control id; a radio button 21 to 25 picks the Planet Type
command: u16 control_id = u16 argument 3     # low 16 bits of wParam: the control id ; 0x43d7aa
if trunc16(control_id - 1) < 2 (unsigned)     # control 1 or 2; the - 1 works on all 32 bits, the - 2 and its borrow on the low 16 ; 0x43d7ae-0x43d7b3
{
    EndDialog 0x4659a7(dialog, zx16(u16 argument 3) control id) ; 0x43d7c0-0x43d7c6
    go to not_handled                                            ; 0x43d7cb
}
if trunc16(control_id - 0x15) < 5 (unsigned)     # radio buttons 21 to 25; the code adds -0x12 to the register already lowered by 3, then subtracts 5 on the low 16 bits ; 0x43d7b5-0x43d7bc
{
    u32 picked = zx16(u16 argument 3) - 0x15     # 0 Small to 4 Custom ; 0x43d7cd-0x43d7d1
    if picked != u32[0x47f3c4] planet_type_selection             ; 0x43d7d4-0x43d7da
    {
        u32[0x47f3c4] planet_type_selection = picked             ; 0x43d7dc
        InvalidateRect 0x465929(GetDlgItem 0x465a61(dialog, 7) picture control, 0 (whole client area), 0 (no erase))     # the painting is drawn again ; 0x43d7e1-0x43d7ee
    }
}
go to not_handled     # any other control                        ; 0x43d7be
not_handled: return 0                                            ; 0x43d7f3
frame pop esi; pop ebx; pop ecx; pop ebp; ret 0x10               ; 0x43d7f5-0x43d7f9
```
