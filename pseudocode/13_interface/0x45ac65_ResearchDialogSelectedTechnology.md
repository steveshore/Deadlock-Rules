# 0x45ac65 ResearchDialogSelectedTechnology
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ac65 |
| Name | ResearchDialogSelectedTechnology |
| Range | 0x45ac65-0x45ac91 44 sha256:19161fb6a5bcc945c979d061009d8aedac6c4c466037755e1b24d638366892ca |
| System | 13 |
| File | 13_interface/0x45ac65_ResearchDialogSelectedTechnology.md |
| Status | written |
| Build order | 0 |
| Tracker | 1971 |
| Rules | F37.5 |
| Arguments | stdcall ret 4; list_box:ptr@[ebp+8] (the Research dialog's technology list box, 0x57f2a8) |
| Returns | i32@eax the technology number stored with the selected list item (LB_GETITEMDATA); -1 (LB_ERR) when nothing is selected |
| Reads | none (the list box through SendMessageA) |
| Writes | none |
| Random | none |
| Calls | 0x465a73 |
| Called by | 0x45ac91 ResearchDialogInitialize; 0x45af0f ResearchDialogCommand |
| Data | none |
| Tests |  |

## What it does

Gives the technology number of the Research dialog's selected list item: LB_GETCURSEL (0x188), its lower 16 bits read signed, then LB_GETITEMDATA (0x199) of that index; with no selection the index is -1 and the result is LB_ERR (-1).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x45ac65-0x45ac68
ptr list_box = argument 1     # the dialog's technology list box ; 0x45ac69
i32 selection = sx16(SendMessageA 0x465a73(list_box, 0x188, 0, 0))     # LB_GETCURSEL; -1 when nothing is selected; only the lower 16 bits kept, signed ; 0x45ac6c-0x45ac7b
return SendMessageA 0x465a73(list_box, 0x199, selection, 0)     # LB_GETITEMDATA: the item's technology number; -1 (LB_ERR) for selection -1 ; 0x45ac7e-0x45ac87
frame pop ebx; pop ebp; ret 4                                ; 0x45ac8c-0x45ac8e
```
