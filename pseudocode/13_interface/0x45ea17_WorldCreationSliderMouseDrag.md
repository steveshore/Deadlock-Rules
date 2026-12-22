# 0x45ea17 WorldCreationSliderMouseDrag
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45ea17 |
| Name | WorldCreationSliderMouseDrag |
| Range | 0x45ea17-0x45ea2f 24 sha256:6011b28c9518ffdd8bf3683a5797bd064ec3f905f55d2954e6137c7870b3a6f2 |
| System | 13 |
| File | 13_interface/0x45ea17_WorldCreationSliderMouseDrag.md |
| Status | written |
| Build order | 1 |
| Tracker | 2054 |
| Rules |  |
| Arguments | stdcall ret 0xc; window:ptr@[ebp+8] (a slider control, 16 to 23 of World Creation 9750); key_state:u8@[ebp+0xc] (the mouse message's wParam, low byte); mouse_position:u32@[ebp+0x10] (its lParam) |
| Returns | none |
| Reads | none |
| Writes | none (0x45e724 sets the value) |
| Random | none |
| Calls | 0x45e724 WorldCreationSliderMove |
| Called by | 0x45ea7d WorldCreationSliderWindowProcedure |
| Data | dialogs.json#dialogs.9750 |
| Tests |  |

## What it does

Handles a mouse move over a slider of the World Creation dialog: while the left button is held it sets the slider's value from the pointer (0x45e724).

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x45ea17-0x45ea18
if (u8 argument 2 & 1) != 0     # MK_LBUTTON: the left button is held ; 0x45ea1a-0x45ea1e
    WorldCreationSliderMove 0x45e724(argument 1, argument 3)     # slider control, mouse position ; 0x45ea20-0x45ea26
end
frame pop ebp; ret 0xc ; 0x45ea2b-0x45ea2c
```
