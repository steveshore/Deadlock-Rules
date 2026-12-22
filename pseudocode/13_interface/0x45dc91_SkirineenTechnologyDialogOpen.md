# 0x45dc91 SkirineenTechnologyDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45dc91 |
| Name | SkirineenTechnologyDialogOpen |
| Range | 0x45dc91-0x45dcb2 33 sha256:e951af9f88c6ded23a605957c0197fd7307bde927b71e729c3ff0b54c12c667b |
| System | 13 |
| File | 13_interface/0x45dc91_SkirineenTechnologyDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 2038 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; parent:ptr@[ebp+8] (window of the black market dialog 13000, Choose Your Poison) |
| Returns | i32@eax the result of DialogBoxParamA: the dialog's own result, or -1 when it cannot be made (the caller 0x45dd65 does not read it) |
| Reads | 0x4dd8bc:u32 program handle |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x45dd65 SkirineenMarketDialogCommand |
| Data | dialogs.json#dialogs.10250 |
| Tests |  |

## What it does

Opens the black market's technology list (template 10250, procedure 0x4279cc) as a modal dialog over the black market dialog and returns its result; Purchase Technology (12) calls it.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45dc91-0x45dc92
return DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 10250, argument 1, 0x4279cc, 0)     # 0x4dd8bc program handle; template 10250, here the technologies for sale; parent window; procedure 0x4279cc; lParam 0; returns when the dialog closes ; 0x45dc94-0x45dca9
frame pop ebp; ret 4 ; 0x45dcae-0x45dcaf
```
