# 0x435171 WorldMapViewTopDownOriginSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x435171 |
| Name | WorldMapViewTopDownOriginSet |
| Range | 0x435171-0x435205 148 sha256:b663eed2f8de3f8dbe6caea2c06af2addc00a34b3329812e33d7656e7dffc0f3 |
| System | 13 |
| File | 13_interface/0x435171_WorldMapViewTopDownOriginSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1120 |
| Rules | UI U4.1 |
| Arguments | stdcall ret 8; column:i32@[ebp+8] (wanted first visible column); row:i32@[ebp+0xc] (wanted first visible row) |
| Returns | none |
| Reads | 0x478018:i32 top-down view origin column (as just set); 0x47801c:i32 top-down view origin row (as just set); 0x4bf67c:i32 visible columns of the top-down view; 0x4bf680:i32 visible rows of the top-down view; 0x47fb6a:i8 world width in cells; 0x47fb6b:i8 world height in cells |
| Writes | 0x478018:i32 top-down view origin column; 0x47801c:i32 top-down view origin row |
| Random | none |
| Calls | none |
| Called by | 0x424d2f MapAreaLayoutForCurrentView; 0x425841 MapAreaScrollBarVerticalMessage; 0x425940 MapAreaScrollBarHorizontalMessage; 0x43532a WorldMapViewCenterOnTerritoryAtCell; 0x43544b MapAreaScrollBySteps |
| Data | none |
| Tests | T3-0x435171-01 |

## What it does

Sets the top-down world view's first visible column and row, each raised to at least 0 and then lowered so that the visible cells stay inside the world.

## How it is used

Used by the relayout, centering, the arrow keys and the scroll bars.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8                    ; 0x435171-0x435174
i32[0x478018] origin_column = the larger of argument 1 column and 0 (signed)     # local [ebp-0x4] holds the 0 ; 0x435177-0x43518e
i32[0x47801c] origin_row = the larger of argument 2 row and 0 (signed)     # local [ebp-0x8] holds the 0 ; 0x435193-0x4351aa
if i32[0x478018] + i32[0x4bf67c] visible_columns > sx8(i8[0x47fb6a] world_columns) (signed) ; 0x4351af-0x4351c3
    i32[0x478018] = sx8(i8[0x47fb6a]) - i32[0x4bf67c]        ; 0x4351c5-0x4351d2
end
if i32[0x47801c] + i32[0x4bf680] visible_rows > sx8(i8[0x47fb6b] world_rows) (signed) ; 0x4351d7-0x4351eb
    i32[0x47801c] = sx8(i8[0x47fb6b]) - i32[0x4bf680]        ; 0x4351ed-0x4351fa
end
frame pop ecx; pop ecx; pop ebp; ret 8     # the two pops of ecx remove the locals ; 0x4351ff-0x435202
```
