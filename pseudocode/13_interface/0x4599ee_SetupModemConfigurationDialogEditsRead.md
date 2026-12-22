# 0x4599ee SetupModemConfigurationDialogEditsRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4599ee |
| Name | SetupModemConfigurationDialogEditsRead |
| Range | 0x4599ee-0x459a6f 129 sha256:8d6b0568dd29639e0f1980d0a18c48c82ca137a3bbe573abacb3bc985b36228a |
| System | 13 |
| File | 13_interface/0x4599ee_SetupModemConfigurationDialogEditsRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 1955 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (Modem/Serial Link Configuration, template 9100); port_record:i32@[ebp+0xc] (number of the modem record to fill; both calls pass 0) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x57ebd8:ptr modem records of the network library, 0x314 bytes each, record 0 (COM 1) is the working copy |
| Writes | modem record: + 0x294 Init text, + 0x2f4 Dial text, + 0x2b4 Answer text, + 0x2d4 Number To Call (at most 31 bytes each, the ending 0 included, through GetDlgItemTextA) |
| Random | none |
| Calls | 0x465971 |
| Called by | 0x459aca SetupModemConfigurationDialogCommand |
| Data | dialogs.json#dialogs.9100 |
| Tests |  |

## What it does

Reads the four edits of Modem/Serial Link Configuration (9100) into one modem record, up to 30 characters each: edit 21 Init, edit 20 Dial, edit 19 Answer and edit 18 Number To Call.

## How it is used

Both calls, for OK (0x459b2a) and for Cancel (0x459c9d), pass record 0: COM 1's record, the dialog's working copy.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4599ee-0x4599f2
i32 port_record = argument 2     # record number; both calls pass 0 ; 0x4599f3
ptr dialog = argument 1                                          ; 0x4599f6
# GetDlgItemTextA stores at most 31 bytes, the ending 0 included: up to 30 characters
GetDlgItemTextA 0x465971(dialog, 21, u32[0x57ebd8] modem_records + port_record * 0x314 + 0x294, 31)     # edit 21 Init Modem ; 0x4599f9-0x459a10
GetDlgItemTextA 0x465971(dialog, 20, u32[0x57ebd8] modem_records + port_record * 0x314 + 0x2f4, 31)     # edit 20 Dial Modem ; 0x459a15-0x459a2c
GetDlgItemTextA 0x465971(dialog, 19, u32[0x57ebd8] modem_records + port_record * 0x314 + 0x2b4, 31)     # edit 19 Answer Modem ; 0x459a31-0x459a48
GetDlgItemTextA 0x465971(dialog, 18, u32[0x57ebd8] modem_records + port_record * 0x314 + 0x2d4, 31)     # edit 18 Number To Call ; 0x459a4d-0x459a64
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x459a69-0x459a6c
```
