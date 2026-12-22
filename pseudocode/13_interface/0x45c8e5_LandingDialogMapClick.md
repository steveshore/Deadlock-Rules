# 0x45c8e5 LandingDialogMapClick
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45c8e5 |
| Name | LandingDialogMapClick |
| Range | 0x45c8e5-0x45c91e 57 sha256:ab6de8b3f7e340333ecdfbf4a16b4907c769188570207a03e6ba0e812e9c5997 |
| System | 13 |
| File | 13_interface/0x45c8e5_LandingDialogMapClick.md |
| Status | written |
| Build order | 8 |
| Tracker | 2007 |
| Rules |  |
| Arguments | stdcall ret 0xc; dialog:ptr@[ebp+8] (window of Select Your Landing Site 9875); mouse_message:u32@[ebp+0xc] (the map window's mouse message, 0x201 to 0x206); click_point:u32@[ebp+0x10] (x in the low 16 bits, y in the high 16 bits) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x57f5e4:u32 landing picker; 0x4dd920:u32 local player |
| Writes | none (the pick is moved by 0x45eeeb) |
| Random | none |
| Calls | 0x426256 BalloonHelpOpen; 0x42621e BalloonHelpClose; 0x45eeeb TerritoryPickerMapClick |
| Called by | 0x45ca9b LandingDialogProcedure |
| Data | dialogs.json#dialogs.9875 |
| Tests |  |

## What it does

Handles a mouse message from the landing dialog's map: a right-button press opens the balloon help at once, every other message closes it; when the local player is the one picking, the message then goes on to the shared picker click 0x45eeeb.

## How it is used

The landing dialog procedure 0x45ca9b calls it for message 0x1A0A, which the map window posts.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x45c8e5-0x45c8e8
u32 mouse_message = argument 2     # the map window's mouse message, 0x201 to 0x206 ; 0x45c8e9
if mouse_message == 0x204     # WM_RBUTTONDOWN ; 0x45c8ec-0x45c8f2
    BalloonHelpOpen 0x426256()     # the balloon for what is under the pointer, at once ; 0x45c8f4-0x45c8f9
else
    BalloonHelpClose 0x42621e() ; 0x45c8fb
end
if u32[0x57f5e4] == u32[0x4dd920]     # 0x57f5e4 landing picker, 0x4dd920 local player ; 0x45c900-0x45c90b
    TerritoryPickerMapClick 0x45eeeb(argument 1, mouse_message, argument 3)     # dialog, mouse message, click point ; 0x45c90d-0x45c914
end
frame pop ebx; pop ebp; ret 0xc ; 0x45c919-0x45c91b
```
