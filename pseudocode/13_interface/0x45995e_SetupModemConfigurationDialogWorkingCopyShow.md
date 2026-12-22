# 0x45995e SetupModemConfigurationDialogWorkingCopyShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45995e |
| Name | SetupModemConfigurationDialogWorkingCopyShow |
| Range | 0x45995e-0x4599ee 144 sha256:dbdfbd55a0e010d693f7ac7a29763402a6632f2135464353f7433cb618501c3b |
| System | 13 |
| File | 13_interface/0x45995e_SetupModemConfigurationDialogWorkingCopyShow.md |
| Status | written |
| Build order | 0 |
| Tracker | 1954 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (Modem/Serial Link Configuration, template 9100); selected_port:i32@[ebp+0xc] (0 to 3 = COM 1 to COM 4) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x57ebd8:ptr modem records of the network library, 0x314 bytes each, record 0 (COM 1) is the working copy: + 0x278 u32 rate, + 0x284 u32 connect mode, + 0x294 Init text, + 0x2b4 Answer text, + 0x2d4 Number To Call, + 0x2f4 Dial text |
| Writes | none |
| Random | none |
| Calls | 0x465a55; 0x4659d7 |
| Called by | 0x459a6f SetupModemConfigurationDialogInitialize |
| Data | dialogs.json#dialogs.9100 |
| Tests |  |

## What it does

Shows the working copy (COM 1's record) in Modem/Serial Link Configuration (9100): the Init, Dial, Answer and number texts in edits 21, 20, 19 and 18, the rate radio among 10 to 17 and the connect radio among 22 to 24. It also checks the selected port's radio among 25 to 28.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45995e-0x459962
ptr dialog = argument 1                                          ; 0x459963
ptr modem_records_cell = 0x57ebd8     # holds the address of the modem records; record 0 (COM 1) is the dialog's working copy; the cell is read again for each field ; 0x459966
SetDlgItemTextA 0x465a55(dialog, 21, u32[modem_records_cell] + 0x294)     # edit 21 Init Modem ; 0x45996b-0x459976
SetDlgItemTextA 0x465a55(dialog, 20, u32[modem_records_cell] + 0x2f4)     # edit 20 Dial Modem ; 0x45997b-0x459986
SetDlgItemTextA 0x465a55(dialog, 19, u32[modem_records_cell] + 0x2b4)     # edit 19 Answer Modem ; 0x45998b-0x459996
SetDlgItemTextA 0x465a55(dialog, 18, u32[modem_records_cell] + 0x2d4)     # edit 18 Number To Call ; 0x45999b-0x4599a6
CheckRadioButton 0x4659d7(dialog, 25, 28, argument 2 + 25)     # port radios COM 1 to COM 4: the selected port ; 0x4599ab-0x4599b7
CheckRadioButton 0x4659d7(dialog, 10, 17, u32[u32[modem_records_cell] + 0x278] + 10)     # rate radios 2400 to 115200 ; 0x4599bc-0x4599cd
CheckRadioButton 0x4659d7(dialog, 22, 24, u32[u32[modem_records_cell] + 0x284] + 22)     # connect radios: Call on Modem, Answer Modem, Direct Connect ; 0x4599d2-0x4599e3
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x4599e8-0x4599eb
```
