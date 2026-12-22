# 0x45ce94 SendMessageDialogTypeRadioSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ce94 |
| Name | SendMessageDialogTypeRadioSet |
| Range | 0x45ce94-0x45cebe 42 sha256:b616ae2ef661161811c3f7853fac71bad2d1c1eb8dcf19cc721713f5fc7f8628 |
| System | 13 |
| File | 13_interface/0x45ce94_SendMessageDialogTypeRadioSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 2015 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (window of the Send Message dialog 13600); message_type:i32@[ebp+0xc] (0 to 3 Random Insult, Threat, Brag, Complaint; 4 Custom) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4af3a8:i32 Send Message type shown |
| Writes | 0x4af3a8:i32 Send Message type shown |
| Random | none |
| Calls | 0x4659d7 |
| Called by | 0x45cfc0 SendMessageDialogInitialize; 0x45d02e SendMessageDialogCommand |
| Data | dialogs.json#dialogs.13600 |
| Tests |  |

## What it does

Ticks the Send Message dialog's radio button 10 + type (10 to 14) and keeps the type in 0x4af3a8; it does nothing when that type is already the one shown.

## How it is used

Init 0x45cfc0 sets the kept type to -1 first so the radio is always ticked; the command code 0x45d02e calls it for clicks on 10 to 14 and with type 4 (Custom) when the edit control 8 sends a command.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x45ce94-0x45ce97
i32 message_type = argument 2     # 0 to 3 Random Insult, Threat, Brag, Complaint; 4 Custom ; 0x45ce98
if message_type != i32[0x4af3a8]     # 0x4af3a8 Send Message type shown ; 0x45ce9b-0x45cea1
    CheckRadioButton 0x4659d7(argument 1, 10, 14, message_type + 10)     # ticks one of the radio buttons 10 to 14 ; 0x45cea3-0x45ceae
    i32[0x4af3a8] = message_type ; 0x45ceb3
end
frame pop ebx; pop ebp; ret 8 ; 0x45ceb9-0x45cebb
```
