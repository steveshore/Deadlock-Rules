# 0x45f05b TerritoryPickerMapTerritoryUnderCursor
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45f05b |
| Name | TerritoryPickerMapTerritoryUnderCursor |
| Range | 0x45f05b-0x45f0d7 124 sha256:ac8cbfc754cb6634bb8f3358e912ed2232c99bb11476940e550c89c0fd69d352 |
| System | 13 |
| File | 13_interface/0x45f05b_TerritoryPickerMapTerritoryUnderCursor.md |
| Status | written |
| Build order | 0 |
| Tracker | 2065 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | i32@eax the territory number of the world cell under the mouse pointer; 0 when the pointer is outside the map |
| Reads | 0x57f814:u32 territory-picker map window; 0x57f810:i32 territory-picker map scale (pixels per world cell); 0x4ee5a0:i16 world cell + 2 territory number (cells 0x4ee59e, 10 bytes each, block (x, y) at + 400 x y + 10 x x) |
| Writes | none |
| Random | none |
| Calls | 0x465983; 0x465989; 0x465953 |
| Called by | 0x45cda6 LandingTerritoryHoverText |
| Data | none |
| Tests |  |

## What it does

Returns the number of the territory under the mouse pointer in the territory-picker map window, or 0 when the pointer is outside it.

## How it is used

Its only caller, LandingTerritoryHoverText 0x45cda6, builds the balloon text of the landing screen.

## Pseudocode

```
# client_rectangle is at [ebp - 0x18] (16 bytes; its right edge at [ebp - 0x10], its bottom edge at [ebp - 0xc]); point is at [ebp - 0x8] (x) and [ebp - 0x4] (y)
frame push ebp; mov ebp, esp; add esp, -0x18 ; 0x45f05b-0x45f05e
GetCursorPos 0x465983(address of point)     # screen coordinates ; 0x45f061-0x45f065
GetClientRect 0x465989(u32[0x57f814], address of client_rectangle)     # 0x57f814 territory-picker map window ; 0x45f06a-0x45f074
MapWindowPoints 0x465953(0, u32[0x57f814], address of point, 1)     # from the screen to the map window's client area ; 0x45f079-0x45f087
if i32[ebp - 0x8] >= 0 and i32[ebp - 0x8] < i32[ebp - 0x10] and i32[ebp - 0x4] >= 0 and i32[ebp - 0x4] < i32[ebp - 0xc] (all signed)     # x within the width, y within the height ; 0x45f08c-0x45f0a6
    i32 cell_column = i32[ebp - 0x8] / i32[0x57f810]     # 0x57f810 map scale, pixels per world cell; signed, rounds toward zero, remainder dropped ; 0x45f0a8-0x45f0b2
    i32 cell_row = i32[ebp - 0x4] / i32[0x57f810]     # signed, rounds toward zero, remainder dropped ; 0x45f0b4-0x45f0b8
    return sx16(i16[0x4ee5a0 + cell_row * 400 + cell_column * 10])     # 0x4ee5a0 world cell + 2 territory number (10-byte cells from 0x4ee59e, 400 bytes a row) ; 0x45f0be-0x45f0cf
end
return 0     # the pointer is outside the map ; 0x45f0d1
frame mov esp, ebp; pop ebp; ret ; 0x45f0d3-0x45f0d6
```
