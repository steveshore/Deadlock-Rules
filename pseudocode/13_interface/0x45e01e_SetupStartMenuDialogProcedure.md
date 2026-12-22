# 0x45e01e SetupStartMenuDialogProcedure
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e01e |
| Name | SetupStartMenuDialogProcedure |
| Range | 0x45e01e-0x45e152 308 sha256:64877f847672649fc93df4581882329b6aab501c2fabfc52506a851da0215af9 |
| System | 13 |
| File | 13_interface/0x45e01e_SetupStartMenuDialogProcedure.md |
| Status | written |
| Build order | 6 |
| Tracker | 2044 |
| Rules | F29.3; F37.4; Assets: Planet paintings (.270416) |
| Arguments | stdcall ret 0x10; dialog:ptr@[ebp+8] (window handle of the start menu dialog 8900); message:u32@[ebp+0xc] (window message); wParam:u32@[ebp+0x10] (WM_COMMAND: low 16 bits the control id; WM_CTLCOLOR messages: the device context); lParam:u32@[ebp+0x14] (WM_CTLCOLOR messages: the control window; WM_DRAWITEM: pointer to the DRAWITEMSTRUCT) |
| Returns | i32@eax 0 for WM_INITDIALOG (the default button is set by 0x4412dd) and every message not handled; 1 for WM_ERASEBKGND, WM_COMMAND and WM_DRAWITEM; for message 0x132 on control 7 the stock brush NULL_BRUSH (never sent) |
| Reads | 0x4b4cac:u32 Mplayer mode; 0x479338:u32 version limits routine (called with key 6, saving: 1 in the full version 0x42fdf4, 0 in the limited one 0x42fd99); 0x47fac4:u32 tutorial done; 0x47fa80:u32 Small Sprites flag; 0x484a8c:address planet paintings list (16-byte records: painting 2 at +0x20, painting 0 with Small Sprites; the address is used as a number); lParam+0x14:u32 DRAWITEMSTRUCT control window; lParam+0x18:u32 DRAWITEMSTRUCT device context |
| Writes | none |
| Random | none |
| Calls | 0x465a61; 0x465b3f; 0x4659ad; indirect@0x45e0c4; 0x4412dd DialogDefaultButtonSet; 0x441339 DialogPlaceCenteredUpperThird; 0x43b1e0 DialogBackgroundErase; 0x45dff8 SetupStartMenuDialogCommand; 0x43acea PaintingDrawInOwnerDrawnControl |
| Called by | ptr in 0x43d264; export @StartGameDialog$qpvuiuil |
| Data | dialogs.json |
| Tests |  |

## What it does

Dialog procedure of the start menu (8900, exported as StartGameDialog; F29.3, UI mghqw6rscwp.170711): WM_INITDIALOG grays Load Game, Tutorial, Quick Start and New Game (12, 15, 14, 13) in Mplayer mode and Load Game when the version has no saving (0x479338 key 6), makes Quick Start (14) the default button, or Tutorial (15) when tutorial done is 0, and centers the box; WM_ERASEBKGND tiles the background; WM_COMMAND goes to 0x45dff8 (ids 2 and 11 to 15 end the menu with their id); WM_DRAWITEM draws planet painting 2 (painting 0 with Small Sprites) of list 0x484a8c in control 7.

## How it is used

Passed to DialogBoxParamA by the start menu state 0x43d264 (setup state 2), which has just called 0x44d0f5, so the default button is always Quick Start.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x45e01e-0x45e021
ptr dialog = argument 1                                          ; 0x45e022
u32 message = argument 2                                         ; 0x45e025
# the message is matched by compares and subtractions: 0x110, 0x14, 0x2b, 0x111, 0x132
if message > 0x110 (signed), go to above_init_dialog            ; 0x45e028-0x45e02d
if message == 0x110, go to init_dialog     # WM_INITDIALOG      ; 0x45e02f
if message - 0x14 == 0, go to erase_background     # WM_ERASEBKGND ; 0x45e031-0x45e034
if message - 0x14 - 0x17 == 0, go to draw_item     # 0x2b WM_DRAWITEM ; 0x45e03a-0x45e03d
go to not_handled                                                ; 0x45e043
above_init_dialog: if message - 0x111 == 0, go to command     # WM_COMMAND ; 0x45e048-0x45e04d
if message - 0x111 - 0x21 != 0, go to not_handled     # 0x132 WM_CTLCOLORMSGBOX, which 32-bit Windows never sends ; 0x45e053-0x45e056

# 0x132: for the picture control 7 give the stock brush 5 (NULL_BRUSH), never reached
if GetDlgItem 0x465a61(dialog, 7) != argument 4 control, go to not_handled ; 0x45e05c-0x45e067
return GetStockObject 0x465b3f(5)     # NULL_BRUSH, a hollow brush ; 0x45e06d-0x45e074

# WM_INITDIALOG: gray the buttons the mode or the version does not allow, set the default button, place the dialog
init_dialog: if u32[0x4b4cac] mplayer_mode != 0     # launched from Mplayer ; 0x45e079-0x45e080
{
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 0xc), 0)     # Load Game (12) grayed ; 0x45e082-0x45e08d
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 0xf), 0)     # Tutorial (15) grayed ; 0x45e092-0x45e09d
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 0xe), 0)     # Quick Start (14) grayed ; 0x45e0a2-0x45e0ad
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 0xd), 0)     # New Game (13) grayed ; 0x45e0b2-0x45e0bd
}
if call through u32[0x479338](6) == 0     # version limits routine, key 6 (saving): the full one 0x42fdf4 gives 1, the limited one 0x42fd99 gives 0 ; 0x45e0c2-0x45e0cc
    EnableWindow 0x4659ad(GetDlgItem 0x465a61(dialog, 0xc), 0)     # Load Game (12) grayed ; 0x45e0ce-0x45e0d9
end
i32 default_button = 0xe     # Quick Start (14)                ; 0x45e0de
if u32[0x47fac4] tutorial_done == 0, default_button = default_button + 1     # Tutorial (15); never, since 0x44d0f5 sets the cell before the menu opens ; 0x45e0e3-0x45e0ec
DialogDefaultButtonSet 0x4412dd(dialog, default_button)          ; 0x45e0ed-0x45e0ef
DialogPlaceCenteredUpperThird 0x441339(dialog)     # centered across, a third down the screen ; 0x45e0f4-0x45e0f5
return 0     # the focus is not set by Windows                   ; 0x45e0fa-0x45e0fc

# WM_ERASEBKGND: tile the background
erase_background: DialogBackgroundErase 0x43b1e0(dialog)         ; 0x45e0fe-0x45e0ff
return 1                                                         ; 0x45e104-0x45e109

# WM_COMMAND: buttons 2 and 11 to 15 end the menu with their id
command: SetupStartMenuDialogCommand 0x45dff8(dialog, argument 3 wParam) ; 0x45e10b-0x45e10f
return 1                                                         ; 0x45e114-0x45e119

# WM_DRAWITEM: the planet painting in control 7 (argument 4 points to the DRAWITEMSTRUCT)
draw_item: i32 painting = 0     # Small Sprites on: painting 0 (Small) ; 0x45e11b
if u32[0x47fa80] small_sprites == 0, painting = painting + 2     # painting 2 (Large) ; 0x45e11d-0x45e126
ptr picture_record = (painting << 4) + 0x484a8c     # 16-byte records of the planet paintings list 0x484a8c ; 0x45e129-0x45e12c
PaintingDrawInOwnerDrawnControl 0x43acea(u32[argument 4 + 0x14] control_window, u32[argument 4 + 0x18] device_context, picture_record)     # argument 4 is read again for each field ; 0x45e132-0x45e13f
return 1                                                         ; 0x45e144-0x45e149
not_handled: return 0                                            ; 0x45e14b
frame pop ebx; pop ebp; ret 0x10                                 ; 0x45e14d-0x45e14f
```
