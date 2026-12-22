# 0x45dc4f SkirineenResourceTradeDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45dc4f |
| Name | SkirineenResourceTradeDialogOpen |
| Range | 0x45dc4f-0x45dc70 33 sha256:a796574a9554fbe8e78e44a3ba6b392d39d9307cff4921a9826cc0bb489a416d |
| System | 13 |
| File | 13_interface/0x45dc4f_SkirineenResourceTradeDialogOpen.md |
| Status | written |
| Build order | 0 |
| Tracker | 2036 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; parent:ptr@[ebp+8] (window of the black market dialog 13000, Choose Your Poison) |
| Returns | i32@eax the result of DialogBoxParamA: the dialog's own result, or -1 when it cannot be made (the caller 0x45dd65 does not read it) |
| Reads | 0x4dd8bc:u32 program handle |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x45dd65 SkirineenMarketDialogCommand |
| Data | dialogs.json#dialogs.13900 |
| Tests |  |

## What it does

Opens Black Market Resources (template 13900, procedure 0x426b88) as a modal dialog over the black market dialog and returns its result; Purchase Resources (10) calls it.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45dc4f-0x45dc50
return DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 13900, argument 1, 0x426b88, 0)     # 0x4dd8bc program handle; template 13900 Black Market Resources; parent window; procedure 0x426b88; lParam 0; returns when the dialog closes ; 0x45dc52-0x45dc67
frame pop ebp; ret 4 ; 0x45dc6c-0x45dc6d
```
