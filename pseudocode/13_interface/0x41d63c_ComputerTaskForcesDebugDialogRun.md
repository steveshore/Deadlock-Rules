# 0x41d63c ComputerTaskForcesDebugDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d63c |
| Name | ComputerTaskForcesDebugDialogRun |
| Range | 0x41d63c-0x41d65e 34 sha256:04d85249572e45a5cf2cd615972bd964b476602278e9f73032315c4d33f3b36d |
| System | 13 |
| File | 13_interface/0x41d63c_ComputerTaskForcesDebugDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 664 |
| Rules | UI U6.6 |
| Arguments | cdecl; none |
| Returns | i32@eax the dialog's result: 0 after OK (the caller does not read it) |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x430561 DebugSwitchesCommand |
| Data | dialogs.json#dialogs.9050 |
| Tests |  |

## What it does

Opens the debug dialog 9050 AI Task Forces as a modal box of the main window (procedure 0x41d5d4, start value 0) and returns the dialog's result.

## How it is used

Run by debug command 991.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x41d63c-0x41d63d
return DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 0x235a, u32[0x4dd8c4] main_window, 0x41d5d4, 0)     # dialog 9050 AI Task Forces, modal, procedure ComputerTaskForcesDebugDialogProcedure 0x41d5d4 ; 0x41d63f-0x41d657
frame pop ebp; ret                                           ; 0x41d65c-0x41d65d
```
