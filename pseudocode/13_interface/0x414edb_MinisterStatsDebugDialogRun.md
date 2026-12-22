# 0x414edb MinisterStatsDebugDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x414edb |
| Name | MinisterStatsDebugDialogRun |
| Range | 0x414edb-0x414f00 37 sha256:1a85895801807ba69ce137267c3fb415050e4865cbd8b81977a20f6a5ab9a8fa |
| System | 13 |
| File | 13_interface/0x414edb_MinisterStatsDebugDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 520 |
| Rules | UI U6.6 |
| Arguments | stdcall ret 4; title:ptr@[ebp+8] (the dialog's title text, 'Debug Message' from debug command 993) |
| Returns | i32@eax the dialog's result: 1 after OK (the caller does not read it) |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x430561 DebugSwitchesCommand |
| Data | dialogs.json#dialogs.5000 |
| Tests |  |

## What it does

Opens the debug dialog 5000 Minister Stats as a modal box of the main window (procedure 0x414dea) with its argument as the title, and returns the dialog's result.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x414edb-0x414edc
return DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x1388, u32[0x4dd8c4] main_window, 0x414dea, argument 1)     # dialog 5000 Minister Stats, modal, procedure MinisterStatsDebugDialogProcedure 0x414dea; argument 1, the title text, is its start value ; 0x414ede-0x414ef7
frame pop ebp; ret 4                                         ; 0x414efc-0x414efd
```
