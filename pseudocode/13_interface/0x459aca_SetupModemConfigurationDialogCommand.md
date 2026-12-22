# 0x459aca SetupModemConfigurationDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x459aca |
| Name | SetupModemConfigurationDialogCommand |
| Range | 0x459aca-0x459ce7 541 sha256:c6bd9e8ce65e889a4b8acd0325b3814a542e3c090d3ba4324f74daf80989120f |
| System | 13 |
| File | 13_interface/0x459aca_SetupModemConfigurationDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 1957 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (Modem/Serial Link Configuration, template 9100); word_parameter:u32@[ebp+0xc] (the control id in the low 16 bits; the whole number is the result of EndDialog) |
| Returns | none (eax is left over) |
| Reads | 0x57ebd8:ptr modem records of the network library, 0x314 bytes each, record 0 (COM 1) is the working copy; 0x57ebdc:i32 selected port (0 to 3) |
| Writes | 0x57ebdc:u32 selected port (port radios); 0x4af0c0:u32 port set flags, one per port (1 for the selected port at OK); modem records: + 0x278 u32 rate and + 0x284 u32 connect mode (working copy by the radios, the selected port's record at OK), + 0x294, + 0x2b4, + 0x2d4 and + 0x2f4 texts (the selected port's record at OK) |
| Random | none |
| Calls | 0x4599ee SetupModemConfigurationDialogEditsRead; 0x4659a7 |
| Called by | 0x459ce7 SetupModemConfigurationDialogProcedure |
| Data | dialogs.json#dialogs.9100 |
| Tests |  |

## What it does

Handles the commands of Modem/Serial Link Configuration (9100): OK reads the edits into the working copy (COM 1's record), copies it into the selected port's record, marks that port as set and ends the dialog; Cancel reads the edits and ends it. The rate and connect radios write to the working copy at once, and the port radios only select the port.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x459aca-0x459acf
u32 word_parameter = argument 2                                  ; 0x459ad0
u32 command = zx16(u16 word_parameter)     # the control id      ; 0x459ad3
# ids above 28 (unsigned) do nothing; the others go through the byte table 0x459aec (29 bytes) and the jump table 0x459b09 (7 addresses): ids 0, 3 to 9 and 18 to 21 do nothing, the rest are the branches below ; 0x459ad6-0x459ae5
if command == 1     # OK                                         ; 0x459ae5
    SetupModemConfigurationDialogEditsRead 0x4599ee(argument 1, 0)     # the four edits into record 0, the working copy ; 0x459b25-0x459b2a
    # copy the working copy (record 0) into the selected port's record; both cells are read again for each field; with COM 1 selected each copy is onto itself
    u32[u32[0x57ebd8] modem_records + i32[0x57ebdc] selected_port * 0x314 + 0x284] connect_mode = u32[u32[0x57ebd8] + 0x284] ; 0x459b2f-0x459b4b
    u32[u32[0x57ebd8] modem_records + i32[0x57ebdc] selected_port * 0x314 + 0x278] rate = u32[u32[0x57ebd8] + 0x278] ; 0x459b52-0x459b6e
    # each text is copied up to and including its ending 0: its length is measured first, then it is copied 4 bytes at a time and the rest by bytes
    copy the text at u32[0x57ebd8] + 0x294 to u32[0x57ebd8] + i32[0x57ebdc] * 0x314 + 0x294     # Init ; 0x459b75-0x459bb5
    copy the text at u32[0x57ebd8] + 0x2f4 to u32[0x57ebd8] + i32[0x57ebdc] * 0x314 + 0x2f4     # Dial ; 0x459bb7-0x459bf7
    copy the text at u32[0x57ebd8] + 0x2b4 to u32[0x57ebd8] + i32[0x57ebdc] * 0x314 + 0x2b4     # Answer ; 0x459bf9-0x459c39
    copy the text at u32[0x57ebd8] + 0x2d4 to u32[0x57ebd8] + i32[0x57ebdc] * 0x314 + 0x2d4     # Number To Call ; 0x459c3b-0x459c7b
    u32[0x4af0c0 + i32[0x57ebdc] selected_port * 4] port_set = 1 ; 0x459c7d-0x459c82
    EndDialog 0x4659a7(argument 1, word_parameter)     # the whole 32-bit wParam: 1 ; 0x459c8d-0x459c96
else if command == 2     # Cancel, also Esc and the close box    ; 0x459ae5
    SetupModemConfigurationDialogEditsRead 0x4599ee(argument 1, 0)     # the edits are kept in the working copy all the same ; 0x459c98-0x459c9d
    EndDialog 0x4659a7(argument 1, word_parameter)     # the whole 32-bit wParam: 2 ; 0x459ca2-0x459cab
else if command is 25 to 28     # port radios COM 1 to COM 4     ; 0x459ae5
    u32[0x57ebdc] selected_port = command - 25     # nothing else changes; the fields keep showing the working copy ; 0x459cad-0x459cb8
else if command is 10 to 17     # rate radios 2400 to 115200     ; 0x459ae5
    u32[u32[0x57ebd8] modem_records + 0x278] rate = command - 10     # in the working copy ; 0x459cba-0x459ccc
else if command is 22 to 24     # connect radios Call on Modem, Answer Modem, Direct Connect ; 0x459ae5
    u32[u32[0x57ebd8] modem_records + 0x284] connect_mode = command - 22     # in the working copy ; 0x459cce-0x459cda
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x459ce0-0x459ce4
```
