# 0x459a6f SetupModemConfigurationDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x459a6f |
| Name | SetupModemConfigurationDialogInitialize |
| Range | 0x459a6f-0x459aca 91 sha256:f45841872a38fcafbc910cc28faa97ead40801dabe7d7e1bad56423d65f3461e |
| System | 13 |
| File | 13_interface/0x459a6f_SetupModemConfigurationDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 1956 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (Modem/Serial Link Configuration, template 9100) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x4af0d0:u32 modem dialog opened before in this run (0 or 1); 0x4af0c0:u32 port set flags, one per port; 0x57ebdc:u32 selected port (0 to 3) |
| Writes | 0x4af0d0:u32 modem dialog opened before in this run (1); 0x57ebdc:u32 selected port (0, first opening only) |
| Random | none |
| Calls | 0x4659d7; 0x4598ac SetupModemConfigurationDialogPortRecordDefaultsSet; 0x45995e SetupModemConfigurationDialogWorkingCopyShow; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x459ce7 SetupModemConfigurationDialogProcedure |
| Data | dialogs.json#dialogs.9100 |
| Tests |  |

## What it does

Initializes Modem/Serial Link Configuration (9100): the first opening in a program run selects COM 1 and sets the default record of each of the four ports. Every opening then shows the working copy with the selected port and centers the box.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x459a6f-0x459a73
ptr dialog = argument 1                                          ; 0x459a74
if u32[0x4af0d0] modem_dialog_opened_before == 0     # first opening in this run of the program ; 0x459a77-0x459a7e
    u32[0x4af0d0] modem_dialog_opened_before = 1                 ; 0x459a80
    u32[0x57ebdc] selected_port = 0     # COM 1                  ; 0x459a8a-0x459a8c
    CheckRadioButton 0x4659d7(dialog, 22, 24, 24)     # Direct Connect; the call of 0x45995e below checks the same radio again ; 0x459a91-0x459a98
    i32 port = 0                                                 ; 0x459a9d
    while port < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x459aad-0x459ab0
        SetupModemConfigurationDialogPortRecordDefaultsSet 0x4598ac(port, u32[0x4af0c0 + port * 4] port_set) ; 0x459a9f-0x459aa7
        port = port + 1                                          ; 0x459aac
    end
end
SetupModemConfigurationDialogWorkingCopyShow 0x45995e(dialog, u32[0x57ebdc] selected_port) ; 0x459ab2-0x459ab9
DialogPlaceCenteredUpperThird 0x441339(dialog)                   ; 0x459abe-0x459abf
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x459ac4-0x459ac7
```
