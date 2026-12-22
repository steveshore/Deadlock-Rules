# 0x451c64 SpritePlaceAtPointInSquareThirds
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x451c64 |
| Name | SpritePlaceAtPointInSquareThirds |
| Range | 0x451c64-0x451cfc 152 sha256:241657c85842b017a60cd211d5188f8a8edbf69dda8f9ac59aa3db9eaf141add |
| System | 14 |
| File | 14_graphics/0x451c64_SpritePlaceAtPointInSquareThirds.md |
| Status | written |
| Build order | 2 |
| Tracker | 1806 |
| Rules | UI U9.3; W4 |
| Arguments | stdcall ret 0xc; sprite:ptr@[ebp+8] (moving-sprite record); column_third:i32@[ebp+0xc] (column in thirds of a settlement square, battle unit +0x19 sign-extended; may be negative for aircraft off the field); row_third:i32@[ebp+0x10] (row in thirds of a square, battle unit +0x1a) |
| Returns | none |
| Reads | none |
| Writes | sprite +0x6:u32 x x 256, +0xa:u32 y x 256 |
| Random | none |
| Calls | 0x449b13 SettlementViewSquareToWindowPoint |
| Called by | 0x451f44 SettlementRoadTrafficSpritePlace; 0x4521dc BattleViewWarriorSpritePlace; 0x45254c BattleExplosionMake; 0x4525df SoundEffectBattleUnitHit; 0x452a38 SoundEffectBattleJuggernautBuildingHit; 0x452ab9 BattleViewBuildingHitEffectShow |
| Data | none |
| Tests |  |

## What it does

Places a sprite at a point given in thirds of a settlement square: the square (column third / 3, row third / 3) is placed in the map-area window by 0x449b13; then x = that x + 50 + ((column third mod 3 - row third mod 3) x 50) / 3 and y = that y + ((column third mod 3 + row third mod 3) x 25 + 50) / 3, each kept x 256 in the sprite's +6 and +0xa. Every division and remainder is signed and rounds toward zero, so a negative part rounds up (-50 / 3 = -16).

## How it is used

Called by the battle sprite placement 0x4521dc (a defense one third further each way), the road walkers 0x451f44, and the effects and hits 0x45254c, 0x4525df, 0x452a38 and 0x452ab9, after the sprite is made by SpriteCreateFromGroup 0x421790 (UI .158626, .212089).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x451c64-0x451c6c
i32 row_third = argument 3                                   ; 0x451c6d
i32 column_third = argument 2                                ; 0x451c70
ptr sprite = argument 1                                      ; 0x451c73
i32 square_column = column_third / 3     # signed, rounds toward zero ; 0x451c76-0x451c80
i32 square_row = row_third / 3     # signed, rounds toward zero; ecx is saved around the division ; 0x451c82-0x451c8d
SettlementViewSquareToWindowPoint 0x449b13(square_column, square_row, address of i32 x (local_0x4), address of i32 y (local_0x8))     # x and y receive the square's place in the map-area window: grid place less the scroll offset plus the view's corner ; 0x451c8e-0x451c98
x = x + 50                                                   ; 0x451c9d
i32 column_part = column_third mod 3     # remainder of the signed division: takes the sign of column_third, -2 to 2 ; 0x451ca1-0x451cab
i32 row_part = row_third mod 3     # remainder of the signed division: takes the sign of row_third, -2 to 2 ; 0x451cad-0x451cb7
x = x + ((column_part - row_part) * 50) / 3     # signed, rounds toward zero (-50 / 3 = -16) ; 0x451cb9-0x451cc8
y = y + ((row_part + column_part) * 25 + 50) / 3     # signed, rounds toward zero ; 0x451ccb-0x451cde
u32[sprite + 0x6] = x << 8     # x in 1/256 pixel (wraps)      ; 0x451ce1-0x451ce7
u32[sprite + 0xa] = y << 8     # y in 1/256 pixel (wraps)      ; 0x451cea-0x451cf0
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x451cf3-0x451cf9
```
