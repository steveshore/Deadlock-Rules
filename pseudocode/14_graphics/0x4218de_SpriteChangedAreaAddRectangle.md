# 0x4218de SpriteChangedAreaAddRectangle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4218de |
| Name | SpriteChangedAreaAddRectangle |
| Range | 0x4218de-0x42192d 79 sha256:f9e90a881d5d1045090f4638befdc68d3aefd2c204d74b030784fe31ce637e69 |
| System | 14 |
| File | 14_graphics/0x4218de_SpriteChangedAreaAddRectangle.md |
| Status | written |
| Build order | 0 |
| Tracker | 745 |
| Rules | UI U9 |
| Arguments | stdcall ret 0x10; left:i32@[ebp+8]; top:i32@[ebp+0xc]; width:i32@[ebp+0x10]; height:i32@[ebp+0x14] (callers pass a sprite's rectangle values +0xe, +0x10, +0x12, +0x14 sign-extended, or a frame's place and size) |
| Returns | none |
| Reads | 0x4bce78:i32 changed area left; 0x4bce7c:i32 changed area top; 0x4bce80:i32 changed area right; 0x4bce84:i32 changed area bottom (the four held as 0x4bce78 + 0, + 4, + 8, + 0xc through a register) |
| Writes | 0x4bce78:i32 changed area left; 0x4bce7c:i32 changed area top; 0x4bce80:i32 changed area right; 0x4bce84:i32 changed area bottom |
| Random | none |
| Calls | none |
| Called by | 0x4213ef SpriteDepthSetAndMoveInList; 0x421841 SpriteFreeWithAttachedSprites; 0x421a1d SpriteFrameSet; 0x421ac3 SpriteScriptsAndMovesStep; 0x4521dc BattleViewWarriorSpritePlace |
| Data | none |
| Tests | T3-0x4218de-01 |

## What it does

Grows the changed area 0x4bce78 (left, top, right, bottom; the rectangle later passed to InvalidateRect) to take in the rectangle left, top, left + width, top + height. Each axis is handled alone with signed comparisons: the left edge takes the new left when it is smaller or when the area's left equals its right (empty across), the right edge takes the new right when it is larger; top and bottom the same way.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4218de-0x4218e3
i32 top = argument 2                                             ; 0x4218e4
i32 left = argument 1                                            ; 0x4218e7
ptr area = 0x4bce78     # changed area: left 0x4bce78, top 0x4bce7c, right 0x4bce80, bottom 0x4bce84 ; 0x4218ea
i32 right = argument 3 + left     # width + left                 ; 0x4218ef-0x4218f2
i32 bottom = argument 4 + top     # height + top                 ; 0x4218f4-0x4218f7
if left < i32[area] (signed) or i32[area] == i32[area + 0x8]     # further left, or the area is empty across ; 0x4218f9-0x421902
    i32[area] = left                                             ; 0x421904
end
if right > i32[area + 0x8] (signed)                              ; 0x421906-0x421909
    i32[area + 0x8] = right                                      ; 0x42190b
end
if top < i32[area + 0x4] (signed) or i32[area + 0x4] == i32[area + 0xc]     # further up, or the area is empty down ; 0x42190e-0x421919
    i32[area + 0x4] = top                                        ; 0x42191b
end
if bottom > i32[area + 0xc] (signed)                             ; 0x42191e-0x421921
    i32[area + 0xc] = bottom                                     ; 0x421923
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x421926-0x42192a
```
