# 0x455ace InitializingNetworkDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455ace |
| Name | InitializingNetworkDialogInitialize |
| Range | 0x455ace-0x455b24 86 sha256:665a6de9fdb5cfeb8f3c1886cfd1570036d1d1df5c62918215fef202778c8029 |
| System | 13 |
| File | 13_interface/0x455ace_InitializingNetworkDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 1902 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Initializing Network box, template 10400, modeless) |
| Returns | none (eax is left holding the result of the last call) |
| Reads | 0x4a1348:ptr text "Initializing Network"; 0x4a134c:ptr text "Deadlock is now registering with the network. ..." |
| Writes | none (the box changes through the Windows calls) |
| Random | none |
| Calls | 0x465a61; 0x4659c5; 0x465aaf; 0x465a55; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x455b24 InitializingNetworkDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Sets up the modeless Initializing Network box (template 10400): removes OK, Cancel and Shut Down (1, 2, 10), sets the title and text 8, and centers the box.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x455ace-0x455ad1
u32 dialog = argument 1 ; 0x455ad2
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 1))     # OK ; 0x455ad5-0x455ade
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 2))     # Cancel ; 0x455ae3-0x455aec
DestroyWindow 0x4659c5(GetDlgItem 0x465a61(dialog, 10))     # the Shut Down check box ; 0x455af1-0x455afa
SetWindowTextA 0x465aaf(dialog, u32[0x4a1348] "Initializing Network")     # title ; 0x455aff-0x455b06
SetDlgItemTextA 0x465a55(dialog, 8, u32[0x4a134c] "Deadlock is now registering with the network. ...")     # text 8 ; 0x455b0b-0x455b14
DialogPlaceCenteredUpperThird 0x441339(dialog) ; 0x455b19-0x455b1a
frame pop ebx; pop ebp; ret 4 ; 0x455b1f-0x455b21
```
