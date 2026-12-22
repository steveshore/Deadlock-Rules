# 0x45a30b MessageBoxButtonLabelsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a30b |
| Name | MessageBoxButtonLabelsSet |
| Range | 0x45a30b-0x45a40c 257 sha256:3fc4a5644ebc5d78667e9a4bca1576c999919842ec5020a0dbdc06ad91a278e3 |
| System | 13 |
| File | 13_interface/0x45a30b_MessageBoxButtonLabelsSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1961 |
| Rules | UI U8.1 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the message box); buttons:i32@[ebp+0xc] (the buttons value of the box) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4a1060:ptr text "Yes"; 0x4a1064:ptr text "No"; 0x4af124:ptr message box button table + 8 label (five 12-byte records from 0x4af11c, one per bit of the buttons value) |
| Writes | none |
| Random | none |
| Calls | 0x465a61; 0x465aaf; 0x4659c5 |
| Called by | 0x45a40c MessageBoxInitialize |
| Data | dialogs.json#message_box; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Labels a message box's buttons from its buttons value: 4, 6 and 7 keep the template's labels, and 0x18 labels control 1 Yes and control 2 No. Any other value labels controls 9, 2 and 1 with the labels of its first, second and third set bit, then removes controls 2 and 1 when only one bit is set and control 1 when two are.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x45a30b-0x45a310
i32 buttons = argument 2                                         ; 0x45a311
if buttons == 4 or buttons == 6 or buttons == 7, return     # the template's own labels stay ; 0x45a314-0x45a329
if buttons == 0x18     # No and Yes, on template 10401           ; 0x45a32f-0x45a332
    SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(argument 1, 1), u32[0x4a1060] "Yes")     # control 1 ; 0x45a334-0x45a345
    SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(argument 1, 2), u32[0x4a1064] "No")     # control 2 ; 0x45a34a-0x45a35b
    return                                                       ; 0x45a360
end
i32 set_bits_seen = 0                                            ; 0x45a365
i32 bit = 0                                                      ; 0x45a367
while bit < 5 (signed)     # tested at the end of each pass; the first pass always runs ; 0x45a3d5-0x45a3d8
    if (buttons & 1) != 0                                        ; 0x45a369-0x45a36f
        # u32[0x4af124 + bit * 12] is the bit's label: &Advice, Cancel, OK, No, Yes
        if set_bits_seen == 0     # first set bit: control 9     ; 0x45a371-0x45a376
            SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(argument 1, 9), u32[0x4af124 + bit * 12]) ; 0x45a37f-0x45a399
        else if set_bits_seen == 1     # second: control 2       ; 0x45a378
            SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(argument 1, 2), u32[0x4af124 + bit * 12]) ; 0x45a39b-0x45a3b5
        else if set_bits_seen == 2     # third: control 1; a fourth or fifth labels nothing ; 0x45a37a-0x45a37d
            SetWindowTextA 0x465aaf(GetDlgItem 0x465a61(argument 1, 1), u32[0x4af124 + bit * 12]) ; 0x45a3b7-0x45a3cc
        end
        set_bits_seen = set_bits_seen + 1                        ; 0x45a3d1
    end
    bit = bit + 1                                                ; 0x45a3d2
    buttons = buttons >> 1 (signed, rounds toward minus infinity) ; 0x45a3d3
end
if set_bits_seen == 1     # one button: control 2 goes, then control 1 below ; 0x45a3da-0x45a3db
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(argument 1, 2))   ; 0x45a3e5-0x45a3f0
end
if set_bits_seen == 1 or set_bits_seen == 2     # two buttons: only control 1 goes; with none or with 3 and more nothing is removed ; 0x45a3dd-0x45a3e3
    DestroyWindow 0x4659c5(GetDlgItem 0x465a61(argument 1, 1))   ; 0x45a3f5-0x45a400
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x45a405-0x45a409
```
