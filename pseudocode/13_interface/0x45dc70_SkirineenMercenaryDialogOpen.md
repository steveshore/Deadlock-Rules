# 0x45dc70 SkirineenMercenaryDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45dc70 |
| Name | SkirineenMercenaryDialogOpen |
| Range | 0x45dc70-0x45dc91 33 sha256:89019d74cc249631a27df576c64b97aecd21ba33b9adf05f9241652fecf69967 |
| System | 13 |
| File | 13_interface/0x45dc70_SkirineenMercenaryDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 2037 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; parent:ptr@[ebp+8] (window of the black market dialog 13000, Choose Your Poison) |
| Returns | i32@eax the result of DialogBoxParamA: the dialog's own result, or -1 when it cannot be made (the caller 0x45dd65 does not read it) |
| Reads | 0x4dd8bc:u32 program handle |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x45dd65 SkirineenMarketDialogCommand |
| Data | dialogs.json#dialogs.12700 |
| Tests |  |

## What it does

Opens the black market's mercenary list (template 12700, procedure 0x427f24) as a modal dialog over the black market dialog and returns its result; Purchase Arms (13) calls it.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45dc70-0x45dc71
return DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 12700, argument 1, 0x427f24, 13)     # 0x4dd8bc program handle; template 12700, here the mercenary list; parent window; procedure 0x427f24; lParam 13, which the procedure never reads; returns when the dialog closes ; 0x45dc73-0x45dc88
frame pop ebp; ret 4 ; 0x45dc8d-0x45dc8e
```
