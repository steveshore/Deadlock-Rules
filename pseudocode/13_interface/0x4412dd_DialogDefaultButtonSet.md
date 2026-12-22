# 0x4412dd DialogDefaultButtonSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4412dd |
| Name | DialogDefaultButtonSet |
| Range | 0x4412dd-0x441339 92 sha256:b58d8b2bf81c61527c8201a5b083545b8e029c6aedbdd969baf569cf6ab23a18 |
| System | 13 |
| File | 13_interface/0x4412dd_DialogDefaultButtonSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1389 |
| Rules | UI U2.3; UI U6 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the dialog's window); control:i32@[ebp+0xc] (id of the new default button) |
| Returns | none (no caller reads eax) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x465a73; 0x465a61; 0x465a1f |
| Called by | 0x42abf6 DiplomacyCustomMessageDialogProcedure; 0x43694d AdvisorQuestionDialogProcedure; 0x44214a ResynchingMachinesDialogProcedure; 0x45b4b0 ConstructionSiteDialogInitialize; 0x45b834 RaceDialogPickerRecordAndPromptShow; 0x45c6c7 LandingDialogPickingPlayerShow; 0x45e01e SetupStartMenuDialogProcedure |
| Data | dialogs.json |
| Tests |  |

## What it does

Makes a control the default button of a dialog: the old default button, if there is one, is set back to a plain push button, and the new one gets the default and the keyboard focus.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x4412dd-0x4412e2
i32 new_default_id = argument 2 ; 0x4412e3
ptr dialog = argument 1 ; 0x4412e6
u32 old_default = SendMessageA 0x465a73(dialog, 0x400, 0, 0)     # DM_GETDEFID: the default button's id in the low 16 bits; 0 when the dialog has none ; 0x4412e9-0x4412f8
if old_default != 0 ; 0x4412fa-0x4412fc
    ptr old_button = GetDlgItem 0x465a61(dialog, zx16(trunc16(old_default))) ; 0x441307-0x44130c
    SendMessageA 0x465a73(old_button, 0xf4, 0, 1)     # BM_SETSTYLE: a plain push button (0), redrawn (1) ; 0x4412fe-0x441302, 0x441311-0x441312
end
SendMessageA 0x465a73(dialog, 0x401, new_default_id, 0)     # DM_SETDEFID ; 0x441317-0x441320
ptr new_button = GetDlgItem 0x465a61(dialog, new_default_id) ; 0x441325-0x441327
SetFocus 0x465a1f(new_button)     # the keyboard focus ; 0x44132c-0x44132d
frame pop edi; pop esi; pop ebx; pop ebp; ret 8 ; 0x441332-0x441336
```
