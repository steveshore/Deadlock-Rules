# 0x455a8f InitializingNetworkDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455a8f |
| Name | InitializingNetworkDialogCommand |
| Range | 0x455a8f-0x455ace 63 sha256:1ed0ea3fcf4f49ca9972c710e34d49d274b110d2d395cd34c2a65116ae649a68 |
| System | 13 |
| File | 13_interface/0x455a8f_InitializingNetworkDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 1901 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the Initializing Network box); command:u32@[ebp+0xc] (the whole wParam, command id in the low 16 bits) |
| Returns | none (eax is left as the last call left it; the caller does not read it) |
| Reads | 0x4a1340:ptr text "Initializing Network Advice"; 0x4a1344:ptr text "NetBios needs to register all the computers to give each station an ID number. ..."; 0x481b0c:address frame record 3 of sprite group 014, picture of the message box (address passed on) |
| Writes | none |
| Random | none |
| Calls | 0x4659a7; 0x45a5fc MessageBoxShow |
| Called by | 0x455b24 InitializingNetworkDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The command step of the Initializing Network box: id 2 (Esc or the close box, the Cancel button being removed) calls EndDialog with the command; Advice (9) shows the "Initializing Network Advice" message box. Other ids do nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x455a8f-0x455a90
u32 command = argument 2     # the whole wParam; its low 16 bits are the command id ; 0x455a92
if trunc16(command) == 2     # only from Esc or the close box: the Cancel button has been removed ; 0x455a95-0x455a9b
    EndDialog 0x4659a7(argument 1 dialog, command)     # on this modeless box it only hides it ; 0x455aa5-0x455aae
else if trunc16(command) == 9     # Advice; any other id does nothing (the jump at 0x455aa3) ; 0x455a9d-0x455aa3
    MessageBoxShow 0x45a5fc(u32[0x4a1340] "Initializing Network Advice", u32[0x4a1344] "NetBios needs to register all the computers to give each station an ID number. ...", 4, 0, 0x481b0c)     # 4: OK alone; 0: no help; 0x481b0c: frame record 3 of sprite group 014 ; 0x455ab0-0x455ac5
end
frame pop ebp; ret 8 ; 0x455aca-0x455acb
```
