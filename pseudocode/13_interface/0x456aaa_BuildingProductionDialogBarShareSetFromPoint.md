# 0x456aaa BuildingProductionDialogBarShareSetFromPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x456aaa |
| Name | BuildingProductionDialogBarShareSetFromPoint |
| Range | 0x456aaa-0x456b03 89 sha256:872b450215fa71d5377195f7e3b235c589a6f3a7443a1138e22d59e20b02e39f |
| System | 13 |
| File | 13_interface/0x456aaa_BuildingProductionDialogBarShareSetFromPoint.md |
| Status | written |
| Build order | 4 |
| Tracker | 1917 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 0xc; bar_window:ptr@[ebp+8] (window of the bar control, passed on); row:i32@[ebp+0xc] (bar row 0 to 4); pointer_x:u16@[ebp+0x10] (low 16 bits of the mouse position, x inside the bar) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x57e9f0:i32 right edge of the client rectangle of bar control 38 (the bar width); 0x57eb40:ptr building record of the Building Production screen; building + 0x19 (5 x i8 bar shares) |
| Writes | none |
| Random | none |
| Calls | 0x45692e BarShareSetOnProductionScreen |
| Called by | 0x456b03 BuildingProductionDialogBarWindowProcedure |
| Data | none |
| Tests |  |

## What it does

Turns the pointer's x in a Building Production percent bar into a share of min(100, x x 100 / (bar width - 1)), rounded down, and sets it through BarShareSetOnProductionScreen 0x45692e when it differs from the row's present share.

## How it is used

Used on a press on a bar and on moves over one with the left button held.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx ; 0x456aaa-0x456ab0
i32 row = argument 2     # bar row 0 to 4 ; 0x456ab1
i32 pointer_x = zx16(u16 argument 3)     # the low 16 bits of the mouse position: x inside the bar control ; 0x456ab4
i32 share = pointer_x * 100 / (i32[0x57e9f0] - 1)     # 0x57e9f0: right edge of the client rectangle of bar control 38, the bar width; the product signed, lower 32 bits kept; the division signed, rounds toward zero; local [ebp-4] ; 0x456ab8-0x456ac7
i32 limit = 100     # local [ebp-8] ; 0x456aca
if limit < share (signed), share = limit     # the code picks the address of the smaller of the two and reads it ; 0x456ad1-0x456ae1
if sx8(i8[u32[0x57eb40] building + row + 0x19]) != share     # the bar's present share ; 0x456ae3-0x456af0
    BarShareSetOnProductionScreen 0x45692e(argument 1 bar_window, row, share) ; 0x456af2-0x456af7
end
frame pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc     # the two pop ecx remove the locals ; 0x456afc-0x456b00
```
