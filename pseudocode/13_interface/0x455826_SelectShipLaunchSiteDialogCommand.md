# 0x455826 SelectShipLaunchSiteDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455826 |
| Name | SelectShipLaunchSiteDialogCommand |
| Range | 0x455826-0x455879 83 sha256:b473ffccc30a297d43ad7de64534fcac0fdb2378a5f8ad61eadf00d4e1489214 |
| System | 13 |
| File | 13_interface/0x455826_SelectShipLaunchSiteDialogCommand.md |
| Status | written |
| Build order | 1 |
| Tracker | 1896 |
| Rules | UI U6.1 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (Select Ship Launch Site, template 9875); command:u16@[ebp+0xc] (command id, the low 16 bits of the wParam) |
| Returns | none (eax is left as the last call left it; the caller does not read it) |
| Reads | 0x4af4d4:i32 picked territory of the territory-picker dialogs; 0x4a1054:ptr text "Oolan's Advice"; 0x4a18f4:ptr text "Specify an ocean territory to launch new ships into. ..."; 0x481b6c:address frame record 9 of sprite group 014, picture of the message box (address passed on) |
| Writes | none |
| Random | none |
| Calls | 0x4659a7; 0x45a5fc MessageBoxShow |
| Called by | 0x455879 SelectShipLaunchSiteDialogProcedure |
| Data | dialogs.json; strings.json#tables.string_pointers; sprite_groups.json#group_014_frames |
| Tests |  |

## What it does

The command step of Select Ship Launch Site (dialog 9875): OK (1) ends the dialog with the picked territory, Cancel (2) with -1, and Advice (9) shows the "Oolan's Advice" message box. Other ids do nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x455826-0x455827
u16 control = u16 argument 2     # the command id: the low 16 bits of the wParam ; 0x455829
if control == 1     # OK ; 0x45582d-0x455830
    EndDialog 0x4659a7(argument 1 dialog, i32[0x4af4d4])     # result: the picked territory ; 0x45583f-0x45584d
else if control == 2     # Cancel, also Esc and the close box ; 0x455832-0x455835
    EndDialog 0x4659a7(argument 1 dialog, -1) ; 0x45584f-0x455859
else if control == 9     # Advice; any other id does nothing (the jump at 0x45583d) ; 0x455837-0x45583d
    MessageBoxShow 0x45a5fc(u32[0x4a1054] "Oolan's Advice", u32[0x4a18f4] "Specify an ocean territory to launch new ships into. ...", 4, 0, 0x481b6c)     # 4: OK alone; 0: no help; 0x481b6c: frame record 9 of sprite group 014 ; 0x45585b-0x455870
end
frame pop ebp; ret 8 ; 0x455875-0x455876
```
