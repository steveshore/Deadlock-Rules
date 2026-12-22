# 0x421363 SpriteSlotUnlinkAndFree
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421363 |
| Name | SpriteSlotUnlinkAndFree |
| Range | 0x421363-0x4213ef 140 sha256:37b359c35e721c6ce46e9a2308a4ea2248ca1a98aca06ee8eee587e96614fd19 |
| System | 14 |
| File | 14_graphics/0x421363_SpriteSlotUnlinkAndFree.md |
| Status | written |
| Build order | 2 |
| Tracker | 736 |
| Rules | UI U9 |
| Arguments | stdcall ret 4; sprite:ptr@[ebp+8] (moving-sprite record in 0x4bce8c-0x4bf40c, or 0) |
| Returns | none |
| Reads | 0x4bce88:ptr sprite_list_head; 0x4bf40c:ptr sprite_list_tail; 0x4bf410:ptr free_chain_head (first free slot); sprite +0x38:ptr next, +0x3c:ptr previous |
| Writes | 0x4bce88:ptr sprite_list_head; 0x4bf40c:ptr sprite_list_tail; 0x4bf410:ptr free_chain_head (the freed slot); previous sprite +0x38:ptr next; next sprite +0x3c:ptr previous; sprite +0x0 to +0x3f (the whole 64-byte record to 0, then +0x38:ptr next free slot = the old free head, +0x3c:ptr previous = 0); old free head +0x3c:ptr previous (the freed slot) |
| Random | none |
| Calls | 0x42133c SpriteActiveListContains; 0x45f34c; 0x430287 DebugLogMessageWrite |
| Called by | 0x421841 SpriteFreeWithAttachedSprites |
| Data | none |
| Tests |  |

## What it does

Frees one moving sprite: when it is in the moving-sprite list (0x42133c) it is unlinked (the head 0x4bce88 and tail 0x4bf40c moved on where it was either), its whole 64-byte record is set to 0, and the slot is put at the head of the free chain 0x4bf410. A null sprite, or one not in the list, only writes "Freeing an invalid ANIM." to DEBUG.TXT.

## How it is used

Called by the sprite free 0x421841 (UI .177977), which first adds the sprite's rectangle to the changed area and afterwards frees the sprites attached to it.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x421363-0x421366
ptr sprite = argument 1                                      ; 0x421367
if sprite != 0 and SpriteActiveListContains 0x42133c(sprite) != 0     # 0x42133c gives 1 when the sprite is in the moving-sprite list, else 0 ; 0x42136a-0x421376
    if u32[sprite + 0x3c] != 0     # it has a previous sprite ; 0x421378-0x42137c
        ptr previous = u32[sprite + 0x3c]                    ; 0x42137e
        u32[previous + 0x38] = u32[sprite + 0x38]     # the previous sprite's next skips it ; 0x421381-0x421384
    end
    if u32[sprite + 0x38] != 0     # it has a next sprite     ; 0x421387-0x42138b
        ptr next = u32[sprite + 0x38]                        ; 0x42138d
        u32[next + 0x3c] = u32[sprite + 0x3c]     # the next sprite's previous skips it ; 0x421390-0x421393
    end
    if sprite == u32[0x4bf40c]     # u32[0x4bf40c] sprite_list_tail ; 0x421396-0x42139c
        u32[0x4bf40c] = u32[sprite + 0x3c]     # the previous sprite becomes the tail ; 0x42139e-0x4213a1
    end
    if sprite == u32[0x4bce88]     # u32[0x4bce88] sprite_list_head ; 0x4213a6-0x4213ac
        u32[0x4bce88] = u32[sprite + 0x38]     # the next sprite becomes the head ; 0x4213ae-0x4213b1
    end
    call 0x45f34c(sprite, 0, 0x40)     # C runtime memset (cdecl): the whole 64-byte record to 0 ; 0x4213b6-0x4213c0
    u32[sprite + 0x38] = u32[0x4bf410]     # u32[0x4bf410] free_chain_head; next free slot = the old head ; 0x4213c3-0x4213c8
    u32[sprite + 0x3c] = 0     # no previous free slot        ; 0x4213cb-0x4213cd
    ptr old_head = u32[0x4bf410]                             ; 0x4213d0
    u32[old_head + 0x3c] = sprite                            ; 0x4213d5
    u32[0x4bf410] = sprite     # the slot heads the free chain; jumps to the return ; 0x4213d8-0x4213de
else
    DebugLogMessageWrite 0x430287(0x477894)     # DEBUG.TXT line "Freeing an invalid ANIM."; nothing else changes ; 0x4213e0-0x4213e5
end
frame pop ebx; pop ebp; ret 4                                ; 0x4213ea-0x4213ec
```
