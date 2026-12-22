# 0x4216fb SpriteListFreeAllAndSlotsReset
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4216fb |
| Name | SpriteListFreeAllAndSlotsReset |
| Range | 0x4216fb-0x421790 149 sha256:13a80f98d3c2df2115fb08fc3a61ab138f912a4ae7b66b5eae8e99185cde997b |
| System | 13 |
| File | 13_interface/0x4216fb_SpriteListFreeAllAndSlotsReset.md |
| Status | written |
| Build order | 4 |
| Tracker | 741 |
| Rules | UI U9.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x4bce88:ptr sprite_list_head; sprite +0x38:ptr next; 0x4bce8c:address moving-sprite slots (the address is used as a number) |
| Writes | 0x4bce8c-0x4bf40c: the 150 moving-sprite slots of 64 bytes, all bytes 0, then sprite +0x38:ptr next slot and +0x3c:ptr previous slot; 0x4bce88:ptr sprite_list_head (0); 0x4bf40c:ptr sprite_list_tail (0); 0x4bf410:ptr free_chain_head (slot 0); 0x477890:i32 drawn_sprite_count, the number of entries in the drawn-sprite list 0x4bf414 (0); the changed area 0x4bce78 through SpriteFreeWithAttachedSprites 0x421841 |
| Random | none |
| Calls | 0x421841 SpriteFreeWithAttachedSprites; 0x45f34c |
| Called by | 0x44ac60 SettlementViewSpritesCreate; 0x44b346 BattleViewSetUpForReplayedBattle |
| Data | none |
| Tests |  |

## What it does

Empties the moving-sprite list: it frees the listed sprites (0x421841), clears all 150 slots of 64 bytes at 0x4bce8c, chains them in slot order as the free chain (head 0x4bf410) and sets the list head, the list tail and the drawn-sprite count 0x477890 to 0.

## How it is used

The settlement view (0x44ac60, at 0x44ac8e) and the set-up of a replayed battle (0x44b346, at 0x44b40b) call it before they make their own sprites.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x4216fb-0x4216ff
ptr slots = 0x4bce8c     # the 150 moving-sprite slots of 64 bytes ; 0x421700
ptr sprite = u32[0x4bce88] sprite_list_head                  ; 0x421705
while sprite != 0     # tested before the first pass and at the end of each pass ; 0x42170a-0x42170c, 0x421719-0x42171b
    ptr next_sprite = u32[sprite + 0x38]     # read before the sprite is freed ; 0x42170e
    SpriteFreeWithAttachedSprites 0x421841(sprite)     # does nothing for a slot that is no longer in the list ; 0x421711-0x421712
    sprite = next_sprite                                     ; 0x421717
end
# When next_sprite was attached to the sprite just freed, it was freed with it and its + 0x38 now leads into the free chain:
# the loop then runs along free slots to the end of that chain and leaves the rest of the list unfreed. The clearing below removes them all the same.
call 0x45f34c(slots, 0, 0x2580)     # C runtime memset: all 150 slots (9,600 bytes) to 0; cdecl, the caller removes 12 bytes ; 0x42171d-0x42172a
i32 slot_number = 0                                          ; 0x42172d
ptr slot = slots                                             ; 0x42172f
while slot_number < 150 (signed)     # tested at the end of each pass; the first pass always runs ; 0x421769-0x42176f
    if slot_number != 149                                    ; 0x421731-0x421737
        u32[slot + 0x38] = slots + 0x40 + slot_number * 64     # next: the slot after this one ; 0x421739-0x421746
    else
        u32[slot + 0x38] = 0     # the last slot ends the chain ; 0x421748-0x42174a
    end
    if slot_number != 0                                      ; 0x42174d-0x42174f
        u32[slot + 0x3c] = slots - 0x40 + slot_number * 64     # previous: the slot before this one ; 0x421751-0x42175e
    else
        u32[slot + 0x3c] = 0                                 ; 0x421760-0x421762
    end
    slot_number = slot_number + 1                            ; 0x421765
    slot = slot + 0x40                                       ; 0x421766
end
u32[0x4bce88] sprite_list_head = 0                           ; 0x421771-0x421773
u32[0x4bf40c] sprite_list_tail = 0                           ; 0x421778-0x42177a
u32[0x4bf410] free_chain_head = slots     # slot 0           ; 0x42177f
i32[0x477890] drawn_sprite_count = 0                         ; 0x421785-0x421787
frame pop esi; pop ebx; pop ebp; ret                         ; 0x42178c-0x42178f
```
