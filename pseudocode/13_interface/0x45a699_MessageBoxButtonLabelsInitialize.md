# 0x45a699 MessageBoxButtonLabelsInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a699 |
| Name | MessageBoxButtonLabelsInitialize |
| Range | 0x45a699-0x45a6cc 51 sha256:acf0b03cc49b1d5f8a44b378662a2a0ffcf2fdac56c859e7cb66f7453079811f |
| System | 13 |
| File | 13_interface/0x45a699_MessageBoxButtonLabelsInitialize.md |
| Status | written |
| Build order | 0 |
| Tracker | 2430 |
| Rules | UI U8.1 |
| Arguments | cdecl; none |
| Returns | none (eax holds the last label address) |
| Reads | 0x4a1810:ptr text "&Advice"; 0x4a105c:ptr text "Cancel"; 0x4a1058:ptr text "OK"; 0x4a1064:ptr text "No"; 0x4a1060:ptr text "Yes" |
| Writes | 0x4af124:ptr label of bit 0 (Advice) in the message box button table; 0x4af130:ptr label of bit 1 (Cancel); 0x4af13c:ptr label of bit 2 (OK); 0x4af148:ptr label of bit 3 (No); 0x4af154:ptr label of bit 4 (Yes) |
| Random | none |
| Calls | none |
| Called by | ptr@0x4b41fe |
| Data | dialogs.json#message_box; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Stores the five message box button labels (&Advice, Cancel, OK, No, Yes) in the button table before WinMain runs.

## How it is used

Reached only through the run-time library's start-up table (pointer at 0x4b41fe).

## Pseudocode

```
# the button table has five 12-byte records from 0x4af11c: + 0 flag, + 4 result, + 8 label; only the labels are stored here
u32[0x4af124] label_of_bit_0 = u32[0x4a1810] "&Advice"           ; 0x45a699-0x45a69e
u32[0x4af130] label_of_bit_1 = u32[0x4a105c] "Cancel"            ; 0x45a6a3-0x45a6a8
u32[0x4af13c] label_of_bit_2 = u32[0x4a1058] "OK"                ; 0x45a6ad-0x45a6b2
u32[0x4af148] label_of_bit_3 = u32[0x4a1064] "No"                ; 0x45a6b7-0x45a6bc
u32[0x4af154] label_of_bit_4 = u32[0x4a1060] "Yes"               ; 0x45a6c1-0x45a6c6
frame ret                                                        ; 0x45a6cb
```
