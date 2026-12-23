# 0x424ff8 MainWindowPartAtPoint
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x424ff8 |
| Name | MainWindowPartAtPoint |
| Range | 0x424ff8-0x425069 113 sha256:bbdd9c4e9d5374fb50d6ba165e2adb2e86ad7258388b8ef41bbdd9ac90f96d10 |
| System | 13 |
| File | 13_interface/0x424ff8_MainWindowPartAtPoint.md |
| Status | written |
| Build order | 0 |
| Tracker | 818 |
| Rules | F37.7 |
| Arguments | stdcall ret 0x10; x:i32@[ebp+8] (window x of the point); y:i32@[ebp+0xc] (window y of the point); inside_x:ptr@[ebp+0x10] (gets x less the part's left edge); inside_y:ptr@[ebp+0x14] (gets y less the part's top edge) |
| Returns | i32@eax the screen part that holds the point, 0 to 4 (0 map area, 1 satellite view, 2 population bar, 3 technology bar, 4 stockpile box), the first in that order when rectangles overlap; -1 for none or in the battle view (the outputs are then left as they were) |
| Reads | 0x47fa9c:u32 view (2 battle); 0x477edc:i32 screen-part rectangles, 5 records of 0x20 bytes: left edge in the window (0x477edc + 0x20 x part), top edge (0x477ee0 + 0x20 x part), width (0x477ee4 + 0x20 x part), height (0x477ee8 + 0x20 x part) |
| Writes | inside_x and inside_y (u32 each, only when a part is found) |
| Random | none |
| Calls | none |
| Called by | 0x42545f BalloonHelpScreenPartTextAtPoint; 0x425a5b MapAreaPointerLeftButtonDown; 0x425b7d MapAreaPointerRightButtonDown; 0x425de4 MapAreaPointerDoubleClick; 0x4339cd DemolishClickOnSettlementSquare; 0x433b44 ColonistDropOnSettlementSquare; 0x434387 UnitDropOnWorldMapTerritory; 0x434649 ColonistsDropOnWorldMapTerritory; 0x434904 StockpileDropOnWorldMapTerritory; 0x435e0a BuildingSetDownClickOnSettlementSquare |
| Data | none |
| Tests |  |

## What it does

Finds which of the main window's five screen parts holds a window point: in the battle view (0x47fa9c = 2) none (-1); otherwise the first part p from 0 to 4 with left <= x < left + width and top <= y < top + height (signed tests) is returned, and the point's offsets from that part's top left corner are stored through the two pointers; -1 when no part holds it.

## How it is used

Each caller passes the mouse point in window coordinates and two locals for the offsets; the right-click help 0x425b7d switches on the part (F37.7 .403551) and the map-area press 0x425a5b acts on it (F37.13 .466646).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x424ff8-0x424ffc
i32 x = argument 1     # window x of the point                    ; 0x424ffd
if u32[0x47fa9c] == 2, go to none     # battle view: no screen part ; 0x425000-0x425007
i32 part = 0                                                     ; 0x425009
while part < 5 (signed)     # the five screen parts: 0 map area, 1 satellite view, 2 population bar, 3 technology bar, 4 stockpile box; tested at the end of each pass, the first pass always runs ; 0x42505b-0x42505e
    i32 inside_x = x - i32[0x477edc + part * 0x20]     # part rectangle left edge; pushed and popped through ebx ; 0x42500b-0x425019
    if inside_x >= 0 (signed)                                    ; 0x42501b-0x42501d
        if inside_x < i32[0x477ee4 + part * 0x20] (signed)     # part rectangle width ; 0x42501f-0x42502a
            i32 inside_y = argument 2 - i32[0x477ee0 + part * 0x20]     # window y less the part rectangle top edge; pushed and popped through esi ; 0x42502c-0x42503b
            if inside_y >= 0 (signed)                            ; 0x42503d-0x42503f
                if inside_y < i32[0x477ee8 + part * 0x20] (signed)     # part rectangle height ; 0x425041-0x42504c
                    u32[argument 3] = inside_x                   ; 0x42504e-0x425051
                    u32[argument 4] = inside_y                   ; 0x425053-0x425056
                    go to done     # returns part in eax; the first part that holds the point wins ; 0x425058
                end
            end
        end
    end
    part = part + 1                                              ; 0x42505a
end
none: part = -1     # or eax, -1                                 ; 0x425060
done: return part     # in eax ; 0x425063
frame pop esi; pop ebx; pop ebp; ret 0x10 ; 0x425063-0x425066
```
