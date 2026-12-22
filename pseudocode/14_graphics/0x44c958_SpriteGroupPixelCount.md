# 0x44c958 SpriteGroupPixelCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44c958 |
| Name | SpriteGroupPixelCount |
| Range | 0x44c958-0x44c971 25 sha256:38dbef4fbc85c1e651f99dd104c22f531fb97cede1d22010992f7914c46d6776 |
| System | 14 |
| File | 14_graphics/0x44c958_SpriteGroupPixelCount.md |
| Status | written |
| Build order | 1 |
| Tracker | 1692 |
| Rules | UI U10.1 |
| Arguments | stdcall ret 4; group:u32@[ebp+8] (sprite group number, 0 to 292; not checked) |
| Returns | i32@eax the bytes the group's pixels take: the sum of width x height of its frames (0x44c92f) |
| Reads | 0x479470:ptr sprite group table, 12-byte entries, +0 the group's frame list (UI U10.1) |
| Writes | none |
| Random | none |
| Calls | 0x44c92f SpriteFrameListPixelCount |
| Called by | 0x44ce6c SpriteSetGlobalLoad; 0x44cf46 SpriteSetLoadFreeingOldSets |
| Data | sprite_groups.json#group_table; sprite_groups.json#groups |
| Tests |  |

## What it does

Gives the number of pixel bytes of a sprite group: the sum of width x height over the frame list of its group table entry (0x479470 + 12 x group).

## How it is used

The global sprite load 0x44ce6c and the phase set load 0x44cf46 add it up over their groups to size the memory block.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44c958-0x44c959
u32 group = argument 1     # sprite group number                 ; 0x44c95b
return SpriteFrameListPixelCount 0x44c92f(u32[0x479470 + group * 12] sprite_group_table frame list)     # group table entry +0; the index is not checked; the count is returned in eax ; 0x44c95e-0x44c968
frame pop ebp; ret 4                                             ; 0x44c96d-0x44c96e
```
