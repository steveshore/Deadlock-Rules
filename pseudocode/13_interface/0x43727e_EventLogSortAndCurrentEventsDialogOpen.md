# 0x43727e EventLogSortAndCurrentEventsDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43727e |
| Name | EventLogSortAndCurrentEventsDialogOpen |
| Range | 0x43727e-0x4372a5 39 sha256:8d6603d9bec66c19ac582542ffcfd5d6a870bebb85ad1db6950d692123416ecf |
| System | 13 |
| File | 13_interface/0x43727e_EventLogSortAndCurrentEventsDialogOpen.md |
| Status | written |
| Build order | 4 |
| Tracker | 1175;194 |
| Rules | Appendix: Event messages |
| Arguments | cdecl; none |
| Returns | i32@eax the dialog's result |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none (the message log is sorted by 0x4364a1) |
| Random | none |
| Calls | 0x4364a1 EventLogSortByPriority; 0x465ab5 |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | dialogs.json#dialogs.10150 |
| Tests |  |

## What it does

Sorts the message log by priority, highest first, and opens the modal Current Events dialog (10150) at entry 0.

## How it is used

The main routine runs it each turn after the shipping messages.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x43727e-0x43727f
EventLogSortByPriority 0x4364a1()                            ; 0x437281
return DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 10150, u32[0x4dd8c4] main_window, 0x4366e5, 0)     # dialog 10150 Current Events, procedure EventMessageDialogProcedure; modal; the last argument is the first log entry to show ; 0x437286-0x43729e
frame pop ebp; ret                                           ; 0x4372a3-0x4372a4
```
