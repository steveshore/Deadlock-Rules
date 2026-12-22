# 0x426539 SkirineenInformationPurchaseDialogMapClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x426539 |
| Name | SkirineenInformationPurchaseDialogMapClick |
| Range | 0x426539-0x42654e 21 sha256:c8ab8dcd303f8d19608abe011c232714ae98eb7e162f6f604d5f53b0b10dce16 |
| System | 13 |
| File | 13_interface/0x426539_SkirineenInformationPurchaseDialogMapClick.md |
| Status | written |
| Build order | 8 |
| Tracker | 856 |
| Rules | UI U6.1 |
| Arguments | stdcall ret 0xc; dialog:u32@[ebp+8] (the picker dialog); mouse_message:u32@[ebp+0xc] (Windows mouse message number); click_point:u32@[ebp+0x10] (x in the low and y in the high 16 bits, in the map window) |
| Returns | none |
| Reads | none |
| Writes | none (the pick through 0x45eeeb) |
| Random | none |
| Calls | 0x45eeeb TerritoryPickerMapClick |
| Called by | 0x426593 SkirineenInformationPurchaseDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Passes a mouse message of the Skirineen spy report picker's map to the shared territory-picker click routine 0x45eeeb, which moves the pick on a left press and posts OK on a double-click.

## How it is used

The step of the dialog procedure 0x426593 for message 0x1a0a, which the map window posts.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x426539-0x42653a
TerritoryPickerMapClick 0x45eeeb(argument 1, argument 2, argument 3)     # dialog, mouse message, click point ; 0x42653c-0x426545
frame pop ebp; ret 0xc                                       ; 0x42654a-0x42654b
```
