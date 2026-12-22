# 0x4213ef SpriteDepthSetAndMoveInList
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4213ef |
| Name | SpriteDepthSetAndMoveInList |
| Range | 0x4213ef-0x421562 371 sha256:ce66fb0b78c67d9dfb526b293d6082c85803094dfe19e1fbddc190741fd7c633 |
| System | 14 |
| File | 14_graphics/0x4213ef_SpriteDepthSetAndMoveInList.md |
| Status | written |
| Build order | 1 |
| Tracker | 737 |
| Rules | UI U9 |
| Arguments | stdcall ret 8; sprite:ptr@[ebp+8] (moving-sprite record in the list); depth:i32@[ebp+0xc] (the new depth, stored as a 16-bit value; compared as a 32-bit signed number) |
| Returns | none |
| Reads | 0x4bce88:ptr sprite_list_head; 0x4bf40c:ptr sprite_list_tail; sprite +0x4:i16 depth, +0xe:i16 left, +0x10:i16 top, +0x12:i16 width, +0x14:i16 height, +0x38:ptr next, +0x3c:ptr previous; each passed sprite +0x4:i16 depth, +0xe, +0x10, +0x12, +0x14 (rectangle values), +0x38:ptr next, +0x3c:ptr previous |
| Writes | sprite +0x4:i16 depth; 0x4bce88:ptr sprite_list_head; 0x4bf40c:ptr sprite_list_tail; sprite +0x38:ptr next, +0x3c:ptr previous; the old and new neighbors' +0x38 next and +0x3c previous; the changed area 0x4bce78 through SpriteChangedAreaAddRectangle 0x4218de |
| Random | none |
| Calls | 0x4218de SpriteChangedAreaAddRectangle |
| Called by | 0x44ab43 SettlementViewBuildingColonistFiguresPlace; 0x44ac60 SettlementViewSpritesCreate; 0x451e85 SettlementRoadTrafficDepthSet; 0x4521dc BattleViewWarriorSpritePlace; 0x45232f SoundEffectBattleUnitFire; 0x45254c BattleExplosionMake; 0x4525df SoundEffectBattleUnitHit; 0x452709 BattleViewMindBlastCastEffectShow; 0x452778 BattleViewMindControlCastEffectShow; 0x452a38 SoundEffectBattleJuggernautBuildingHit; 0x452ab9 BattleViewBuildingHitEffectShow; 0x452b50 SoundEffectBattleUnitDeath |
| Data | none |
| Tests |  |

## What it does

Sets a moving sprite's depth (16-bit value +4) and, when the new depth puts it out of order with its neighbor on that side, unlinks it and links it in again at its sorted place in the list 0x4bce88-0x4bf40c: made deeper it goes before the first sprite of equal or greater depth (or after the tail), made shallower after the last sprite still shallower or equal (or at the head). When it moves, its own rectangle and the rectangles of the sprites it passes (all but one) are added to the changed area 0x4bce78.

## How it is used

Called after a sprite is made or placed, with the depth that orders it among the settlement view's drawing passes (U5.2): the battle sprite placement 0x4521dc with the depth of 0x45208e (UI .212089), effects and building hits with fixed depths such as 30001 and 30002, and the settlement figures and buildings of 0x44ab43 and 0x44ac60.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x4213ef-0x4213f5
i32 new_depth = argument 2                                   ; 0x4213f6
ptr sprite = argument 1                                      ; 0x4213f9
if new_depth == sx16(i16[sprite + 0x4]), return     # the depth is already that (compared as 32-bit numbers); jumps to 0x42155a ; 0x4213fc-0x421402
i32 old_depth = sx16(i16[sprite + 0x4])     # kept in local_0x4 ; 0x421408-0x42140c
i16[sprite + 0x4] = trunc16(new_depth)     # the depth is set before any test below ; 0x42140f
if u32[0x4bce88] == u32[0x4bf40c], return     # u32[0x4bce88] sprite_list_head, u32[0x4bf40c] sprite_list_tail; one sprite (or none) in the list ; 0x421413-0x42141e
if new_depth > old_depth (signed)     # deeper: it may move toward the tail ; 0x421424-0x421427
    ptr passed = u32[sprite + 0x38]     # next: the first neighbor the sprite may move past ; 0x421429
    if passed != 0 and new_depth <= sx16(i16[passed + 0x4]) (signed), return     # still no deeper than the next sprite: it stays ; 0x42142c-0x421438
else
    passed = u32[sprite + 0x3c]     # previous: the first neighbor the sprite may move past ; 0x42143d
    if passed != 0 and new_depth >= sx16(i16[passed + 0x4]) (signed), return     # still no shallower than the previous sprite: it stays ; 0x421440-0x42144a
end
if passed == 0, return     # no neighbor on that side: it is already at that end of the list ; 0x421450-0x421452
SpriteChangedAreaAddRectangle 0x4218de(sx16(i16[sprite + 0xe]), sx16(i16[sprite + 0x10]), sx16(i16[sprite + 0x12]), sx16(i16[sprite + 0x14]))     # the sprite's own rectangle: left, top, width, height ; 0x421458-0x42146c
# take the sprite out of the list (its own links stay as they were)
if sprite == u32[0x4bce88]                                   ; 0x421471-0x421477
    u32[0x4bce88] = u32[sprite + 0x38]     # the next sprite becomes the head ; 0x421479-0x421481
else
    ptr previous = u32[sprite + 0x3c]                        ; 0x421483
    u32[previous + 0x38] = u32[sprite + 0x38]                ; 0x421486-0x421489
end
if sprite == u32[0x4bf40c]                                   ; 0x42148c-0x421492
    u32[0x4bf40c] = u32[sprite + 0x3c]     # the previous sprite becomes the tail ; 0x421494-0x42149c
else
    ptr next = u32[sprite + 0x38]                            ; 0x42149e
    u32[next + 0x3c] = u32[sprite + 0x3c]                    ; 0x4214a1-0x4214a4
end
if new_depth > old_depth (signed)     # walk toward the tail  ; 0x4214a7-0x4214ac
    while new_depth > sx16(i16[passed + 0x4]) (signed) and passed != u32[0x4bf40c]     # stop at the first sprite of depth >= the new depth, or at the tail ; 0x4214ca-0x4214da
        SpriteChangedAreaAddRectangle 0x4218de(sx16(i16[passed + 0xe]), sx16(i16[passed + 0x10]), sx16(i16[passed + 0x12]), sx16(i16[passed + 0x14]))     # the passed sprite's rectangle ; 0x4214ae-0x4214c2
        passed = u32[passed + 0x38]     # next                ; 0x4214c7
    end
else
    while passed != u32[0x4bce88] and new_depth < sx16(i16[u32[passed + 0x3c] + 0x4]) (signed)     # go on while the sprite before is still deeper than the new depth ; 0x4214f8-0x421509
        SpriteChangedAreaAddRectangle 0x4218de(sx16(i16[passed + 0xe]), sx16(i16[passed + 0x10]), sx16(i16[passed + 0x12]), sx16(i16[passed + 0x14]))     # the passed sprite's rectangle ; 0x4214dc-0x4214f0
        passed = u32[passed + 0x3c]     # previous            ; 0x4214f5
    end
end
if passed == u32[0x4bf40c] and new_depth > sx16(i16[passed + 0x4]) (signed)     # deeper than the tail: link after it ; 0x42150b-0x421519
    ptr tail = u32[0x4bf40c]                                 ; 0x42151b
    u32[tail + 0x38] = sprite                                ; 0x421520
    u32[sprite + 0x3c] = u32[0x4bf40c]                       ; 0x421523-0x421528
    u32[sprite + 0x38] = 0                                   ; 0x42152b-0x42152d
    u32[0x4bf40c] = sprite     # the sprite becomes the tail  ; 0x421530
    return     # jumps to 0x42155a                            ; 0x421536
end
# link the sprite in before passed
if passed == u32[0x4bce88]                                   ; 0x421538-0x42153e
    u32[0x4bce88] = sprite     # the sprite becomes the head  ; 0x421540-0x421546
else
    ptr before = u32[passed + 0x3c]                          ; 0x421548
    u32[before + 0x38] = sprite                              ; 0x42154b
end
u32[sprite + 0x3c] = u32[passed + 0x3c]                      ; 0x42154e-0x421551
u32[passed + 0x3c] = sprite                                  ; 0x421554
u32[sprite + 0x38] = passed                                  ; 0x421557
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     ; 0x42155a-0x42155f
```
