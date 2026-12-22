# 0x42775a SkirineenTechnologyDialogListSelectionGet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42775a |
| Name | SkirineenTechnologyDialogListSelectionGet |
| Range | 0x42775a-0x42777d 35 sha256:bb1ee1807a01db9520acf420c7886ed4d401ab2df0d5f4fe1766b0d4eb9812ca |
| System | 13 |
| File | 13_interface/0x42775a_SkirineenTechnologyDialogListSelectionGet.md |
| Status | written |
| Build order | 0 |
| Tracker | 884 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; list_window:ptr@[ebp+8] (window of a list box) |
| Returns | i32@eax the selected row, 0 or more, or -1 when no row is selected (the low 16 bits of the list box answer, read as signed) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x465a73 |
| Called by | 0x42777d SkirineenTechnologyDialogInitialize; 0x427824 SkirineenTechnologyDialogCommand |
| Data | none |
| Tests |  |

## What it does

Returns the selected row of a list box (LB_GETCURSEL), or -1 when no row is selected.

## How it is used

The Skirineen technology dialog (10250) passes its list 6 at initialization 0x42777d and in its commands 0x427824.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x42775a-0x42775b
i32 row = sx16(trunc16(SendMessageA 0x465a73(argument 1, 0x188, 0, 0)))     # LB_GETCURSEL: the selected row, -1 (LB_ERR) when none; only the low 16 bits are kept, read as signed ; 0x42775d-0x42776e
return row     # the code sets a row of -1 to -1 again, which changes nothing ; 0x427771-0x427776
frame pop ebp; ret 4                                         ; 0x427779-0x42777a
```
