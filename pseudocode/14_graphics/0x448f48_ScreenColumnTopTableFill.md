# 0x448f48 ScreenColumnTopTableFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x448f48 |
| Name | ScreenColumnTopTableFill |
| Range | 0x448f48-0x448f63 27 sha256:a4f777adfb092563966e72e343fdef35cd9518baebbe5329565d4031c33ed653 |
| System | 14 |
| File | 14_graphics/0x448f48_ScreenColumnTopTableFill.md |
| Status | written |
| Build order | 0 |
| Tracker | 1619 |
| Rules | UI U9.2 |
| Arguments | stdcall ret 4; top_value:u32@[ebp+8] (the bottom limit a column may be drawn up from: the picture height 0x577f78 for the ground picture of the settlement view and of a replayed battle, the column clip box's bottom 0x4d1e64 for the isometric world map) |
| Returns | none |
| Reads | none |
| Writes | 0x575468-0x576868:u32 column top table, 1,280 entries, one per screen column (the top of what that column already holds), each set to top_value |
| Random | none |
| Calls | none |
| Called by | 0x432dfc WorldMapViewIsometricDraw; 0x449bd3 SettlementPictureGroundMake |
| Data | none |
| Tests | T3-0x448f48-01 |

## What it does

Sets all 1,280 entries of the column top table 0x575468 to the given value, so that the height-field drawing that follows (columns drawn only above what each screen column already holds) starts from an empty picture.

## How it is used

The isometric world map view 0x432dfc calls it with the column clip box's bottom before its diamond cells (U4.3); the ground builder 0x449bd3 calls it with the picture height before the battle field or settlement ground (U9.2).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x448f48-0x448f49
u32 top_value = argument 1                                   ; 0x448f4b
i32 screen_column = 0                                        ; 0x448f4e
while screen_column < 0x500 (1,280; signed)     # tested at the end of each pass; the first pass always runs ; 0x448f58-0x448f5d
    u32[0x575468 + screen_column * 4] column_top_table = top_value ; 0x448f50
    screen_column = screen_column + 1                        ; 0x448f57
end
frame pop ebp; ret 4                                         ; 0x448f5f-0x448f60
```
