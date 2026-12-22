# 0x4373ba MessageViewingOptionsDialogRun
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4373ba |
| Name | MessageViewingOptionsDialogRun |
| Range | 0x4373ba-0x4373dc 34 sha256:bbfd232585fb14d5f32222d9c70ce974cb41378dcbebdb48bbbdda5637b590e4 |
| System | 13 |
| File | 13_interface/0x4373ba_MessageViewingOptionsDialogRun.md |
| Status | written |
| Build order | 0 |
| Tracker | 1177 |
| Rules | Appendix: Event messages |
| Arguments | cdecl; none |
| Returns | i32@eax the dialog's result (1 OK, 2 Cancel) |
| Reads | 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | none |
| Random | none |
| Calls | 0x465ab5 |
| Called by | 0x444b09 MainWindowCommand |
| Data | dialogs.json#dialogs.14500 |
| Tests |  |

## What it does

Opens the modal Message Viewing Options dialog (14500) over the main window.

## How it is used

Run by menu command 151 (Ctrl+F).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4373ba-0x4373bb
return DialogBoxParamA 0x465ab5(u32[0x4dd8bc] program_handle, 14500, u32[0x4dd8c4] main_window, 0x4372a5, 0)     # dialog 14500 Message Viewing Options, procedure MessageViewingOptionsDialogProcedure; modal ; 0x4373bd-0x4373d5
frame pop ebp; ret                                           ; 0x4373da-0x4373db
```
