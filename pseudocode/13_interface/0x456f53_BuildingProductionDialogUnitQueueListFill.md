# 0x456f53 BuildingProductionDialogUnitQueueListFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456f53 |
| Name | BuildingProductionDialogUnitQueueListFill |
| Range | 0x456f53-0x456fac 89 sha256:40f80581f63a2b0e818835805e64bf1ea74df1193f7c760b413aca27cfa43578 |
| System | 13 |
| File | 13_interface/0x456f53_BuildingProductionDialogUnitQueueListFill.md |
| Status | written |
| Build order | 0 |
| Tracker | 1922 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (Building Production, 12500 or 12600) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x57eb40:ptr building record of the Building Production screen; building + 0x23 (4 x u8 unit types of the queue slots, 0 = empty); 0x4af004:text "A" (address passed on) |
| Writes | none (the list changes through the Windows messages) |
| Random | none |
| Calls | 0x465a61; 0x465a73 |
| Called by | 0x457318 BuildingProductionDialogCommand; 0x4578e6 BuildingProductionDialogInitialize |
| Data | dialogs.json; strings.json#tables.one_character_texts |
| Tests |  |

## What it does

Empties the Unit Queue list (control 6) of Building Production and adds one placeholder row for each of the building's four queue slots that is not empty, giving the row the slot number as its item data. The dialog paints the rows itself.

## How it is used

Called by the dialog initialization 0x4578e6 (0x45779c) and by the command step 0x457318 after the queue changes (0x457650, 0x457a6b).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi ; 0x456f53-0x456f57
u32 list_window = GetDlgItem 0x465a61(argument 1 dialog, 6)     # the Unit Queue list ; 0x456f58-0x456f62
SendMessageA 0x465a73(list_window, 0x184, 0, 0)     # LB_RESETCONTENT: empties the list ; 0x456f64-0x456f6e
i32 slot = 0 ; 0x456f73
while slot < 4 (signed)     # tested at the end of each pass; the first pass always runs ; 0x456fa1-0x456fa4
    if u8[u32[0x57eb40] building + slot + 0x23] != 0     # the unit type in this queue slot, 0 = empty ; 0x456f75-0x456f7f
        i32 item = SendMessageA 0x465a73(list_window, 0x180, 0, 0x4af004 "A")     # LB_ADDSTRING: a placeholder text, the row is painted by the dialog; returns the new row's number ; 0x456f81-0x456f8e
        SendMessageA 0x465a73(list_window, 0x19a, item, slot)     # LB_SETITEMDATA: the slot number 0 to 3 ; 0x456f93-0x456f9b
    end
    slot = slot + 1 ; 0x456fa0
end
frame pop esi; pop ebx; pop ebp; ret 4 ; 0x456fa6-0x456fa9
```
