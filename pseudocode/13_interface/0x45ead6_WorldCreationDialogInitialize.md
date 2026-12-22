# 0x45ead6 WorldCreationDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ead6 |
| Name | WorldCreationDialogInitialize |
| Range | 0x45ead6-0x45eb74 158 sha256:7b0863b2f88d22d55ad5eb09ba87ce4a25527ffe58616a5501761f18fdeb2d4a |
| System | 13 |
| File | 13_interface/0x45ead6_WorldCreationDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 2057 |
| Rules | F18.1 |
| Arguments | stdcall ret 4; dialog:u32@[ebp+8] (window of dialog 9750 World Creation) |
| Returns | none |
| Reads | 0x47fb60-0x47fb73:world settings block: 0x47fb60+0xa:i8 width, 0x47fb60+0xb:i8 height, 0x47fb60+0xc:i8 Terrain Color 0 to 4, 0x47fb60+0xd to 0x47fb60+0x11:i8 terrain shares Oceans, Plains, Forests, Marshes, Mountains, 0x47fb60+0x12:i8 territory size; 0x57f80c:u32 Terrain Color chosen in the World Creation dialog, 0 to 4 |
| Writes | 0x57f80c:u32 Terrain Color chosen in the World Creation dialog, 0 to 4; 0x4af45c-0x4af4cc:World Creation slider rows (8 x 14 bytes): 0x4af45c+0x4:u16 value of each row (0x4af45c + 14 x row + 4), 0x4af45c+0xa:u32 window of each row's slider control (0x4af45c + 14 x row + 0xa) |
| Random | none |
| Calls | 0x4659d7; 0x465a61; 0x465a31; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45ec40 WorldCreationDialogProcedure |
| Data | setup.json#tables.world_creation_sliders; dialogs.json |
| Tests |  |

## What it does

Opens dialog 9750 World Creation with the current world settings: copies the Terrain Color into the dialog's working cell 0x57f80c and checks its radio (11 to 15), sets the slider values of rows 0 to 7 (Width, Height, Territory Size, Oceans, Plains, Forests, Marshes, Mountains) from the world settings block, sign-extended and not checked against the slider ranges, stores each slider control's window (controls 16 to 23) in its row and gives it the slider window procedure 0x45ea7d, then places the dialog centered in the upper third.

## How it is used

Called by the dialog procedure 0x45ec40 on WM_INITDIALOG (message 0x110); OK (0x45eb74) writes the values back.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x45ead6-0x45eadb
u32 dialog = argument 1     # window of dialog 9750 World Creation ; 0x45eadc
ptr sliders = 0x4af45c     # slider rows, 14 bytes each: +0 minimum, +2 maximum, +4 value, +6 value at the press, +8 percent sign, +0xa window ; 0x45eadf
ptr world_block = 0x47fb60     # world settings block ; 0x45eae4
u32[0x57f80c] = sx8(i8[world_block + 0xc])     # Terrain Color chosen in the dialog, 0 to 4 <- 0x47fb6c ; 0x45eae9-0x45eaed
u16[sliders + 0x4] = trunc16(sx8(i8[world_block + 0xa]))     # row 0 Width <- 0x47fb6a ; 0x45eaf3-0x45eaf7
u16[sliders + 0x12] = trunc16(sx8(i8[world_block + 0xb]))     # row 1 Height <- 0x47fb6b ; 0x45eafb-0x45eaff
u16[sliders + 0x20] = trunc16(sx8(i8[world_block + 0x12]))     # row 2 Territory Size <- 0x47fb72 ; 0x45eb03-0x45eb07
i32 row = 3                                                      ; 0x45eb0b
while row <= 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45eb22-0x45eb25
    u16[sliders + row * 14 + 0x4] = trunc16(sx8(i8[world_block + row + 0xa]))     # rows 3 to 7 Oceans, Plains, Forests, Marshes, Mountains <- 0x47fb6d to 0x47fb71 ; 0x45eb10-0x45eb1c
    row = row + 1                                                ; 0x45eb21
end
CheckRadioButton 0x4659d7(dialog, 0xb, 0xf, u32[0x57f80c] + 0xb)     # radios 11 to 15 Earth like, Tropical, Martian, Icy, Dry ; 0x45eb27-0x45eb35
i32 control = 0x10                                               ; 0x45eb3a
while control <= 0x17 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45eb62-0x45eb65
    u32 slider_window = GetDlgItem 0x465a61(dialog, control)     # controls 16 to 23, the slider readouts ; 0x45eb3f-0x45eb41
    u32[sliders + control * 14 - 0xd6] = slider_window     # row (control - 16) + 0xa ; 0x45eb46-0x45eb4d
    SetWindowLongA 0x465a31(slider_window, -4, 0x45ea7d)     # GWL_WNDPROC: the slider window procedure 0x45ea7d ; 0x45eb54-0x45eb5c
    control = control + 1                                        ; 0x45eb61
end
DialogPlaceCenteredUpperThird 0x441339(dialog)                    ; 0x45eb67-0x45eb68
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x45eb6d-0x45eb71
```
