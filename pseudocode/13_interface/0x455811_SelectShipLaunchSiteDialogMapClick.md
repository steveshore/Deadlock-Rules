# 0x455811 SelectShipLaunchSiteDialogMapClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x455811 |
| Name | SelectShipLaunchSiteDialogMapClick |
| Range | 0x455811-0x455826 21 sha256:4cd503e89f7b3378c7fa6223c582dddacaf6d2dcd40b5a5446d54ae8f0a6b5cc |
| System | 13 |
| File | 13_interface/0x455811_SelectShipLaunchSiteDialogMapClick.md |
| Status | written |
| Build order | 8 |
| Tracker | 1895 |
| Rules | UI U6.1 |
| Arguments | stdcall ret 0xc; dialog:ptr@[ebp+8] (Select Ship Launch Site, template 9875); mouse_message:u32@[ebp+0xc] (0x201 left press or 0x203 left double-click act, others are ignored); click_point:u32@[ebp+0x10] (x in the low 16 bits, y in the high 16 bits) |
| Returns | none (eax is left as 0x45eeeb leaves it; the caller does not read it) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x45eeeb TerritoryPickerMapClick |
| Called by | 0x455879 SelectShipLaunchSiteDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Passes a click on the map of the Select Ship Launch Site dialog to the shared territory-picker click 0x45eeeb, which moves the pick to an offered ocean on a left press and posts OK on a double-click.

## How it is used

Run by the dialog's procedure 0x455879 for message 0x1a0a, which the map window posts with the mouse message and the click point.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x455811-0x455812
TerritoryPickerMapClick 0x45eeeb(argument 1 dialog, argument 2 mouse_message, argument 3 click_point)     # 0x201 (left press) moves the pick to an offered territory, 0x203 (left double-click) posts OK ; 0x455814-0x45581d
frame pop ebp; ret 0xc ; 0x455822-0x455823
```
