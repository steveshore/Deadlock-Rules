# 0x427d05 SkirineenMercenaryDialogListRowDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427d05 |
| Name | SkirineenMercenaryDialogListRowDraw |
| Range | 0x427d05-0x427d5b 86 sha256:6f42a152b5c4f07dc6f2567e825c2c7419d9bc7b963075d502632fbe905eaf9e |
| System | 13 |
| File | 13_interface/0x427d05_SkirineenMercenaryDialogListRowDraw.md |
| Status | written |
| Build order | 7 |
| Tracker | 894 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 0xc; dialog:ptr@[ebp+8] (window of the Skirineen mercenary dialog, template 12700); control:u16@[ebp+0xc] (control id); draw_item:ptr@[ebp+0x10] (the draw-item record) |
| Returns | none (eax is left as the last step left it; the caller 0x427f24 returns 1) |
| Reads | draw_item + 0x8 (u32 row number, -1 for an empty list), + 0x2c (u32 row item data: the unit type) |
| Writes | the 80-byte local row text (ebp-0x50) |
| Random | none |
| Calls | 0x45f34c; 0x4659f5; 0x456c74 UnitTypeListRowDraw |
| Called by | 0x427f24 SkirineenMercenaryDialogProcedure |
| Data | dialogs.json#dialogs.12700 |
| Tests |  |

## What it does

Draws one row of list 6 of the Skirineen mercenary dialog 12700 (WM_DRAWITEM): reads the row's own text (the unit type's name and the price) and draws it with the unit type's icon through 0x456c74. Other controls and an empty list are ignored.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x50; push ebx; push esi     # local_0x50 is the 80-byte row text ; 0x427d05-0x427d0c
ptr draw_item = argument 3     # the draw-item record: + 8 row number, + 0x2c row item data ; 0x427d0d
u32 control = zx16(u16 argument 2)                           ; 0x427d10
if control == 6 and u32[draw_item + 8] != -1     # the offer list, and a row that exists (-1: an empty list) ; 0x427d14-0x427d1f
    call 0x45f34c(address of local_0x50, 0, 0x50)     # C runtime memset: clears the text; cdecl, the caller removes 12 bytes ; 0x427d21-0x427d2e
    SendDlgItemMessageA 0x4659f5(argument 1, control, 0x189, u32[draw_item + 8], address of local_0x50)     # LB_GETTEXT: the row's own text, the unit type's name and the price ; 0x427d31-0x427d41
    UnitTypeListRowDraw 0x456c74(draw_item, u32[draw_item + 0x2c], address of local_0x50)     # the row's item data is the unit type ; 0x427d46-0x427d4e
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc       ; 0x427d53-0x427d58
```
