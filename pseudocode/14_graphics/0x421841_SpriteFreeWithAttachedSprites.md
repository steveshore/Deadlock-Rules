# 0x421841 SpriteFreeWithAttachedSprites
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421841 |
| Name | SpriteFreeWithAttachedSprites |
| Range | 0x421841-0x4218ad 108 sha256:915785aa334bf5def2229268a1879a12940b3febb395397842529829522adf84 |
| System | 14 |
| File | 14_graphics/0x421841_SpriteFreeWithAttachedSprites.md |
| Status | written |
| Build order | 3 |
| Tracker | 743 |
| Rules | UI U9 |
| Arguments | stdcall ret 4; sprite:ptr@[ebp+8] (moving-sprite record; one not in the moving-sprite list, or 0, does nothing) |
| Returns | none |
| Reads | 0x4bce88:ptr sprite_list_head; 0x4bce8c:address moving-sprite slots (the address is used as a number, to find the slot number); sprite +0xe:i16 left, +0x10:i16 top, +0x12:i16 width, +0x14:i16 height; each listed sprite +0x0:u8 flags (0x10 attached), +0x32:u16 parent slot, +0x38:ptr next |
| Writes | the changed area 0x4bce78 through SpriteChangedAreaAddRectangle 0x4218de; the sprite's slot, the list and the free chain through SpriteSlotUnlinkAndFree 0x421363; the same for every sprite attached to it, through itself |
| Random | none |
| Calls | 0x42133c SpriteActiveListContains; 0x4218de SpriteChangedAreaAddRectangle; 0x421363 SpriteSlotUnlinkAndFree; 0x421841 SpriteFreeWithAttachedSprites |
| Called by | 0x4216fb SpriteListFreeAllAndSlotsReset; 0x421841 SpriteFreeWithAttachedSprites; 0x421ac3 SpriteScriptsAndMovesStep; 0x42cf85 BattleUnitDamageAddAndDestroy; 0x42e3da BattleUnitLeaveFieldAndMoveToRetreatTerritory |
| Data | none |
| Tests |  |

## What it does

Frees a moving sprite and every sprite attached to it: when 0x42133c finds it in the moving-sprite list, its rectangle (+0xe, +0x10, +0x12, +0x14) goes to the changed area, it is unlinked and its slot freed (0x421363), and then the list is walked from its head and every sprite with flag 0x10 whose +0x32 equals the freed sprite's slot number is freed the same way (recursively, so its own attached sprites go too). A sprite that is not in the list, or 0, does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x421841-0x421845
ptr sprite = argument 1                                      ; 0x421846
if SpriteActiveListContains 0x42133c(sprite) != 0     # 1 when the sprite is in the moving-sprite list 0x4bce88; else nothing is done ; 0x421849-0x421851
    SpriteChangedAreaAddRectangle 0x4218de(sx16(i16[sprite + 0xe]), sx16(i16[sprite + 0x10]), sx16(i16[sprite + 0x12]), sx16(i16[sprite + 0x14])) ; 0x421853-0x421867
    i32 slot = (sprite - 0x4bce8c) / 64     # its slot number in the moving-sprite slots; signed, rounds toward zero (adds 63 when negative, then sar 6) ; 0x42186c-0x42187b
    SpriteSlotUnlinkAndFree 0x421363(sprite)                 ; 0x42187e-0x42187f
    ptr other = u32[0x4bce88]     # sprite_list_head          ; 0x421884
    if other != 0                                            ; 0x421889-0x42188b
        while other != 0     # tested at the end of each pass; the first pass always runs ; 0x42188d
            ptr next = u32[other + 0x38]     # taken before the free below ; 0x42188d
            if (u8[other + 0x0] & 0x10) != 0 and trunc16(slot) == u16[other + 0x32]     # attached to the freed sprite ; 0x421890-0x421899
                SpriteFreeWithAttachedSprites 0x421841(other)     # this routine: frees it and the sprites attached to it ; 0x42189b-0x42189c
            end
            other = next                                     ; 0x4218a1-0x4218a5
        end
    end
end
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x4218a7-0x4218aa
```
