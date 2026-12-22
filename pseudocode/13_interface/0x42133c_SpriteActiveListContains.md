# 0x42133c SpriteActiveListContains
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42133c |
| Name | SpriteActiveListContains |
| Range | 0x42133c-0x421363 39 sha256:90b4dbda5fb0eb9676d75c05d0b2508ffad78718feba8e678d1f415560ec397b |
| System | 13 |
| File | 13_interface/0x42133c_SpriteActiveListContains.md |
| Status | written |
| Build order | 0 |
| Tracker | 735 |
| Rules | UI U9 |
| Arguments | stdcall ret 4; sprite:ptr@[ebp+8] (moving-sprite record, or 0) |
| Returns | i32@eax 1 when the sprite is in the moving-sprite list, else 0 (also for sprite 0) |
| Reads | 0x4bce88:ptr sprite_list_head; sprite +0x38:ptr next |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x421363 SpriteSlotUnlinkAndFree; 0x421841 SpriteFreeWithAttachedSprites |
| Data | none |
| Tests |  |

## What it does

Returns 1 when the given sprite is in the moving-sprite list (walked from the head 0x4bce88 along the next links at + 0x38), else 0.

## How it is used

Both routines that free sprites ask it first: 0x421841 does nothing for a sprite that is not in the list, and 0x421363 only writes a debug line.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x42133c-0x42133d
ptr sprite = argument 1                                      ; 0x42133f
ptr listed = u32[0x4bce88] sprite_list_head                  ; 0x421342
while listed != 0     # tested before the first pass and at the end of each pass ; 0x421347-0x421349, 0x421359-0x42135b
    if sprite == listed                                      ; 0x42134b-0x42134d
        return 1     # jumps to the frame exit               ; 0x42134f-0x421354
    end
    listed = u32[listed + 0x38]     # next sprite            ; 0x421356
end
return 0                                                     ; 0x42135d
frame pop ebp; ret 4                                         ; 0x42135f-0x421360
```
