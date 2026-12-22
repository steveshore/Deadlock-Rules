# 0x4219d9 SpriteListDrawUpToDepth
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4219d9 |
| Name | SpriteListDrawUpToDepth |
| Range | 0x4219d9-0x421a15 60 sha256:26bdbaa5c63cb5947698417cbf83545702e0503ef368b12105474723853de6eb |
| System | 13 |
| File | 13_interface/0x4219d9_SpriteListDrawUpToDepth.md |
| Status | written |
| Build order | 4 |
| Tracker | 749 |
| Rules | UI U5.2 |
| Arguments | stdcall ret 8; first_sprite:ptr@[ebp+8] (moving-sprite record of the list 0x4bce88 to start from, or 0); depth_limit:i32@[ebp+0xc] (every sprite whose depth, word + 4, is this or less, signed, is drawn) |
| Returns | ptr@eax the first sprite not drawn (its depth is above the limit), or 0 when the list ended |
| Reads | 0x477890:i32 drawn_sprite_count, the number of entries in the drawn-sprite list 0x4bf414 (its address is held in a register); sprite + 4 (i16 depth), + 0x38 (ptr next sprite) |
| Writes | 0x477890:i32 drawn_sprite_count, 1 added for each sprite drawn; 0x4bf414:ptr drawn-sprite list, 4 bytes per entry, entry drawn_sprite_count = the sprite drawn (no bound on the count, UI .177977) |
| Random | none |
| Calls | 0x421569 SpritePlaceAndDraw |
| Called by | 0x44a66f SettlementViewDraw |
| Data | none |
| Tests |  |

## What it does

Draws the moving sprites of the depth-sorted list from the given one on (0x421569), as long as each one's depth (word + 4, signed) is no greater than the limit, and after drawing each one puts it in the drawn-sprite list 0x4bf414 and adds 1 to its count 0x477890; returns the first sprite it did not draw, or 0.

## How it is used

The settlement view draw 0x44a66f starts with the list head 0x4bce88 and passes on the sprite returned: for the square at place 0 to 35, with D = 100 x place, cuts up to D + 50, D + 75 and D + 99, and last every sprite left (0x7fff); during a battle replay whose battle record byte + 0xb is 0, one call from the head up to 0x7fff only.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi        ; 0x4219d9-0x4219de
i32 depth_limit = argument 2     # the deepest depth drawn in this cut; its low word is the x a bad-parent sprite is blitted at (0x421569) ; 0x4219df
ptr sprite = argument 1     # the first sprite of the cut: a sprite of the list 0x4bce88, or 0 ; 0x4219e2
ptr drawn_count_cell = 0x477890     # drawn_sprite_count, kept in a register; its low word 0x7890 (30864) is the y a bad-parent sprite is blitted at ; 0x4219e5
while sprite != 0 and depth_limit >= sx16(i16[sprite + 4]) (signed)     # sprite + 4 depth; tested before the first pass and again at the end of each pass ; 0x4219ea, 0x421a00-0x421a0a
    SpritePlaceAndDraw 0x421569(sprite)                           ; 0x4219ec-0x4219ed
    u32[0x4bf414 + u32[drawn_count_cell] * 4] = sprite     # drawn-sprite list entry; no bound on the count (UI .177977) ; 0x4219f2-0x4219f4
    u32[drawn_count_cell] = u32[drawn_count_cell] + 1     # 0x477890 drawn_sprite_count ; 0x4219fb
    sprite = u32[sprite + 0x38]     # next sprite of the list     ; 0x4219fd
end
return sprite     # the first sprite deeper than the limit, or 0 at the end of the list ; 0x421a0c
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                   ; 0x421a0e-0x421a12
```
