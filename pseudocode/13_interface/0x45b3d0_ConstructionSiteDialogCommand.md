# 0x45b3d0 ConstructionSiteDialogCommand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45b3d0 |
| Name | ConstructionSiteDialogCommand |
| Range | 0x45b3d0-0x45b442 114 sha256:415f2b0c4890d7136e2d35c3505cca75f78abde16e8e77e5e92e196ae6553239 |
| System | 13 |
| File | 13_interface/0x45b3d0_ConstructionSiteDialogCommand.md |
| Status | written |
| Build order | 24 |
| Tracker | 1976 |
| Rules | F37.9 + B5 |
| Arguments | stdcall ret 8; dialog:u32@[ebp+8] (the construction-site box window, template 10400); command:u32@[ebp+0xc] (the WM_COMMAND wParam from 0x45b64b: control id in the lower 16 bits, the only part tested; the whole value is the EndDialog result) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x57f2bc:ptr construction-site building of the box (set by the initialization 0x45b4b0); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); 0x4a1054:ptr text "Oolan's Advice" (message box title); 0x4a18c0:ptr text "This construction site requires more materials before labor may be assigned to it. ..."; 0x481bcc: picture record passed as the fifth argument of the message box 0x45a5fc (group 014 frame 15; not read here); building + 0x2 (u16 flags value), + 0x8 (i16 territory number) |
| Writes | building + 0x2 (u16 flags value: the switched-on bit, value 4, flipped) of the box's building; the same settings are then written again on this machine by 0x428525 through 0x445d30 |
| Random | none |
| Calls | 0x4659a7; 0x45a5fc MessageBoxShow; 0x445d30 SendBuildingSettings |
| Called by | 0x45b64b ConstructionSiteDialogProcedure |
| Data | dialogs.json#dialogs.10400; dialogs.json#message_box; strings.json#tables.string_pointers |
| Tests |  |

## What it does

Handles the construction-site box's commands (template 10400, spec F37.9, B5) by the lower 16 bits of wParam: ids 1 and 2 close the box with the whole wParam as its result; Advice (9) shows Oolan's Advice on the materials still needed; Shut Down (10) flips the building's switched-on bit (flags 16-bit value + 0x2, value 4) without reading the check box and sends the settings as command 26 (SendBuildingSettings 0x445d30, which also applies them on this machine). Any other id does nothing.

## How it is used

Called by the box's procedure 0x45b64b on WM_COMMAND with (window, wParam); the box is opened by the building orders 0x433f8f for one of the colony's own buildings whose materials are not all in. Draw order: it draws no random number; SendBuildingSettings 0x445d30's apply 0x428525 > 0x4281d3 draws none, and the send, SendCommand 0x446945, draws nothing: it waits and applies received commands only for a computer player (0x446989), never for the local player here.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x45b3d0-0x45b3d1
u32 command = argument 2     # the WM_COMMAND wParam from 0x45b64b: control id in the lower 16 bits (the only part tested), notification code in the upper 16 bits ; 0x45b3d3
u32 id_less_one = command - 1                                    ; 0x45b3d6-0x45b3d8
if trunc16(id_less_one) < 2 (unsigned)     # sub dx, 2 borrows: control id 1 or 2 (the box's only button, relabeled OK by the initialization, or Esc) ; 0x45b3d9-0x45b3dd
    EndDialog 0x4659a7(argument 1, command)     # closes the box; its result is the whole wParam ; 0x45b3ec-0x45b3f5
else if trunc16(id_less_one - 2 - 6) == 0     # control id 9, Advice ; 0x45b3df-0x45b3e3
    MessageBoxShow 0x45a5fc(u32[0x4a1054] text_oolans_advice, u32[0x4a18c0] text_construction_site_advice, 4, 0, 0x481bcc)     # "Oolan's Advice": "This construction site requires more materials before labor may be assigned to it. ..."; buttons 4 (OK), help 0, picture record 0x481bcc ; 0x45b3f7-0x45b411
else if trunc16(id_less_one - 2 - 6 - 1) == 0     # control id 10, Shut Down; any other id does nothing ; 0x45b3e5-0x45b3ea
    ptr building = u32[0x57f2bc] construction_site_building     ; 0x45b413
    u16[building + 0x2] = u16[building + 0x2] ^ 4     # flags 16-bit value: the switched-on bit (value 4) is flipped, whatever the check box shows ; 0x45b418
    SendBuildingSettings 0x445d30(0x4f241e territory_records + sx16(i16[u32[0x57f2bc] + 0x8]) * 0x6ce, u32[0x57f2bc])     # the building's territory (building + 8, territory number; product signed, lower 32 bits kept) and the building: command 26 ; 0x45b41d-0x45b439
end
frame pop ebp; ret 8                                             ; 0x45b43e-0x45b43f
```
