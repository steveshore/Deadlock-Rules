# 0x441390 LandingDialogPlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441390 |
| Name | LandingDialogPlace |
| Range | 0x441390-0x441405 117 sha256:ec3417616ebbede88372aa900bead7bfd3cd79b51ede693f3bc8bfa2a562f346 |
| System | 13 |
| File | 13_interface/0x441390_LandingDialogPlace.md |
| Status | written |
| Build order | 0 |
| Tracker | 1391 |
| Rules | UI U2.3 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Select Your Landing Site window) |
| Returns | none (no caller reads eax) |
| Reads | 0x4dd8ec:i32 screen width; 0x4dd8f0:i32 screen height |
| Writes | none |
| Random | none |
| Calls | 0x465a91; 0x465a2b |
| Called by | 0x45c91e LandingDialogInitialize |
| Data | dialogs.json |
| Tests |  |

## What it does

Places Select Your Landing Site centered across the screen with a third of the free height above it, or 225 pixels from the right edge when the box width + 450 is more than the screen width. The size is kept and the box is brought to the front.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi ; 0x441390-0x441397
ptr dialog = argument 1 ; 0x441398
GetWindowRect 0x465a91(dialog, address of rectangle)     # the 16-byte local at [ebp - 0x10]: + 0 left, + 4 top, + 8 right, + 0xc bottom; the result is not tested ; 0x44139b-0x4413a0
i32 width = i32[rectangle + 8] - i32[rectangle + 0] ; 0x4413a5-0x4413a8
i32 height = i32[rectangle + 0xc] - i32[rectangle + 4] ; 0x4413ab-0x4413ae
if width + 450 > i32[0x4dd8ec] screen_width (signed) ; 0x4413b1-0x4413bd
    i32 x = i32[0x4dd8ec] screen_width - width - 225     # 225 pixels from the right edge ; 0x4413bf-0x4413cd
else
    i32 x = (i32[0x4dd8ec] screen_width - width) / 2     # signed, rounds toward zero ; 0x4413cf-0x4413db
end
i32 y = (i32[0x4dd8f0] screen_height - height) / 3     # signed, rounds toward zero, the quotient kept ; 0x4413de-0x4413eb
SetWindowPos 0x465a2b(dialog, 0, x, y, 0, 0, 1)     # 0 = in front of the other windows; flag 1 = keep the size ; 0x4413ed-0x4413f8
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x4413fd-0x441402
```
