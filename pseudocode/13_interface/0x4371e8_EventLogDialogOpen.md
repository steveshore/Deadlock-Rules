# 0x4371e8 EventLogDialogOpen
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4371e8 |
| Name | EventLogDialogOpen |
| Range | 0x4371e8-0x43722d 69 sha256:c704774836a2f8c5008600f9354ad58612e24c0b20654dd8b73b89a3b2f07489 |
| System | 13 |
| File | 13_interface/0x4371e8_EventLogDialogOpen.md |
| Status | written |
| Build order | 1 |
| Tracker | 1173 |
| Rules | Appendix: Event messages |
| Arguments | cdecl; none |
| Returns | i32@eax the dialog's result, or the result of the message box 0x45a5fc |
| Reads | 0x5720d8:i32 message log count; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window; 0x47d3d8:text 'Event Log'; 0x47d3e2:text 'There are no events which require your attention.'; 0x481b5c:picture record, frame 8 of sprite group 014 (the address is passed only) |
| Writes | none |
| Random | none |
| Calls | 0x465ab5; 0x45a5fc MessageBoxShow |
| Called by | 0x444b09 MainWindowCommand; ptr@0x480e00; ptr@0x481220 |
| Data | dialogs.json#dialogs.10100; strings.json#tables.code_literals; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

Opens the modal Event Log (dialog 10100) when the message log holds any message; otherwise shows the "Event Log" message box "There are no events which require your attention."

## How it is used

Reached by the Events Report command (803, F5) and by the Events button of the toolbar tables 0x480e00 and 0x481220.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4371e8-0x4371e9
if i32[0x5720d8] message_log_count != 0                      ; 0x4371eb-0x4371f2
    return DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 10100, u32[0x4dd8c4] main_window, 0x458f68, 0)     # dialog 10100 Event Log, procedure EventLogDialogProcedure; modal ; 0x4371f4-0x43720c
    frame pop ebp; ret                                       ; 0x437211-0x437212
end
return MessageBoxShow 0x45a5fc(0x47d3d8 "Event Log", 0x47d3e2 "There are no events which require your attention.", 4, 0, 0x481b5c)     # 4 = the OK button alone, 0 = no help, picture frame 8 of sprite group 014 ; 0x437213-0x437226
frame pop ebp; ret                                           ; 0x43722b-0x43722c
```
