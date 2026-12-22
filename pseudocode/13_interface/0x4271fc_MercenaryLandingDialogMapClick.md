# 0x4271fc MercenaryLandingDialogMapClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4271fc |
| Name | MercenaryLandingDialogMapClick |
| Range | 0x4271fc-0x427211 21 sha256:87b810ce746cc4a19368d5523e1bded59f9412216ab495ca9e212b5d393ceb92 |
| System | 13 |
| File | 13_interface/0x4271fc_MercenaryLandingDialogMapClick.md |
| Status | written |
| Build order | 8 |
| Tracker | 874 |
| Rules | UI U4.5 |
| Arguments | stdcall ret 0xc; dialog:ptr@[ebp+8] (window of the mercenary landing picker, template 9875); mouse_message:u32@[ebp+0xc] (the original mouse message); click_point:u32@[ebp+0x10] (the point of the click) |
| Returns | none (eax is left as 0x45eeeb left it; the caller 0x427297 returns 1) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x45eeeb TerritoryPickerMapClick |
| Called by | 0x427297 MercenaryLandingDialogProcedure |
| Data | none |
| Tests |  |

## What it does

Passes a mouse message from the mercenary landing picker's map window (message 0x1A0A) to the shared territory picker routine 0x45eeeb, which moves the pick on a left press and posts OK on a double-click.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4271fc-0x4271fd
TerritoryPickerMapClick 0x45eeeb(argument 1, argument 2, argument 3)     # dialog, the original mouse message, the click point ; 0x4271ff-0x427208
frame pop ebp; ret 0xc                                       ; 0x42720d-0x42720e
```
