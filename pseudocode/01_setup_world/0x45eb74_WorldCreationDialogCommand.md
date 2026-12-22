# 0x45eb74 WorldCreationDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45eb74 |
| Name | WorldCreationDialogCommand |
| Range | 0x45eb74-0x45ec40 204 sha256:9b55ebcd4f5ef36f401b83fbe6f0184b71eea124c702697a8708f1c65cc4d70c |
| System | 1 |
| File | 01_setup_world/0x45eb74_WorldCreationDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 2058 |
| Rules | F18.1 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (window of the World Creation dialog 9750); command_word:u32@[ebp+0xc] (the WM_COMMAND wParam: control id in the low 16 bits, notification code in the high 16 bits; compared whole) |
| Returns | none (eax is left as the last call left it; the caller 0x45ec40 returns 1) |
| Reads | 0x57f80c:u32 Terrain Color chosen in the World Creation dialog, 0 to 4 (read as u8 for OK); 0x4af460:u8 World Creation slider value, low byte (slider rows 0x4af45c, 8 rows of 14 bytes, value value at +4; rows 0 Width, 3 to 7 the terrains read at 0x4af460 + 14 x row); 0x4af46e:u8 slider row 1 (Height) value, low byte; 0x4af47c:u8 slider row 2 (Territory Size) value, low byte; 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a1714:ptr text "Choose how you would like your world to be constructed."; 0x481b6c: picture record passed as the fifth argument of the message box 0x45a5fc (not read here) |
| Writes | 0x47fb6c:u8 Terrain Color of the world (0 to 4); 0x47fb6a:u8 world width in cells; 0x47fb6b:u8 world height in cells; 0x47fb72:u8 territory size; 0x47fb6d-0x47fb72:u8 Oceans, Plains, Forests, Marshes and Mountains percents (written as 0x47fb6a + row, rows 3 to 7); 0x57f80c:u32 Terrain Color chosen in the dialog |
| Random | none |
| Calls | 0x4659a7; 0x45a5fc MessageBoxShow; 0x465a61; 0x465929 |
| Called by | 0x45ec40 WorldCreationDialogProcedure |
| Data | setup.json#tables.world_creation_sliders; dialogs.json |
| Tests |  |

## What it does

Handles the commands of the World Creation dialog (F18.1): OK (1) copies the low byte of each slider value into the world block (width, height, territory size, the five terrain percents) and the chosen Terrain Color into 0x47fb6c, then ends the dialog with 1; Cancel (2) ends it with 2 and copies nothing; Advice (9) shows Oolan's note; radios 11 to 15 choose Terrain Color 0 to 4 and, when it changes, redraw the planet picture (control 7). Any other command does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                    ; 0x45eb74-0x45eb75
u32 command_word = argument 2     # the whole 32-bit WM_COMMAND wParam, notification code included ; 0x45eb77
u32 rest = command_word     # the switch below subtracts from a copy ; 0x45eb7a
if command_word == 1, go to ok     # dec, then zero ; 0x45eb7c-0x45eb7d
if command_word == 2, go to cancel     # dec, then zero ; 0x45eb7f-0x45eb80
if command_word == 9, go to advice     # sub 7, then zero ; 0x45eb82-0x45eb85
rest = command_word - 11     # add -2 ; 0x45eb87
if rest - 5 borrows, go to terrain_color     # rest below 5 unsigned: command_word 11 to 15, the Terrain Color radio buttons ; 0x45eb8a-0x45eb8d
go to done     # any other command does nothing ; 0x45eb93
ok: u8[0x47fb6c] = u8[0x57f80c]     # Terrain Color 0 to 4 <- the dialog's chosen color (low byte) ; 0x45eb98-0x45eb9d
u8[0x47fb6a] = u8[0x4af460]     # world width in cells <- slider row 0 (Width) value, low byte ; 0x45eba2-0x45eba7
u8[0x47fb6b] = u8[0x4af46e]     # world height in cells <- slider row 1 (Height) value, low byte ; 0x45ebac-0x45ebb1
u8[0x47fb72] = u8[0x4af47c]     # territory size <- slider row 2 (Territory Size) value, low byte ; 0x45ebb6-0x45ebbb
i32 row = 3                                                     ; 0x45ebc0
while row <= 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45ebda-0x45ebdd
    u8[0x47fb6a + row] = u8[0x4af460 + row * 14]     # 0x47fb6d to 0x47fb71 Oceans, Plains, Forests, Marshes, Mountains percent <- slider rows 3 to 7 value, low byte; row * 14 as (row << 3) - row, then x 2 ; 0x45ebc5-0x45ebd3
    row = row + 1                                               ; 0x45ebd9
end
EndDialog 0x4659a7(dialog = argument 1, 1)     # result 1: OK ; 0x45ebdf-0x45ebe4
go to done                                                      ; 0x45ebe9
cancel: EndDialog 0x4659a7(dialog = argument 1, 2)     # result 2: Cancel; nothing is copied ; 0x45ebeb-0x45ebf0
go to done                                                      ; 0x45ebf5
advice: MessageBoxShow 0x45a5fc(u32[0x4a1054], u32[0x4a1714], 4, 0, 0x481b6c)     # message box "Oolan's Advice": "Choose how you would like your world to be constructed.", type 4, picture record 0x481b6c ; 0x45ebf7-0x45ec0c
go to done                                                      ; 0x45ec11
terrain_color: if command_word - 11 != u32[0x57f80c]     # a color other than the chosen one ; 0x45ec13-0x45ec1e
    u32[0x57f80c] = command_word - 11     # the dialog's chosen Terrain Color, 0 to 4 ; 0x45ec20-0x45ec23
    u32 picture_window = GetDlgItem 0x465a61(argument 1, 7)     # the planet picture box ; 0x45ec28-0x45ec31
    InvalidateRect 0x465929(picture_window, 0, 0)     # redraw it with the new color's painting, background not erased ; 0x45ec36-0x45ec37
end
done: frame pop ebp; ret 8     # eax is left as the last step left it; the caller 0x45ec40 returns 1 ; 0x45ec3c-0x45ec3d
```
