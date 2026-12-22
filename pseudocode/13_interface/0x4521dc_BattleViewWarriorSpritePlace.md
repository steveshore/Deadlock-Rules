# 0x4521dc BattleViewWarriorSpritePlace
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4521dc |
| Name | BattleViewWarriorSpritePlace |
| Range | 0x4521dc-0x4522fa 286 sha256:9ab929c5a6911ee01d04448c29d6531edd27ed4675b8ab3f850cf4a691c68770 |
| System | 13 |
| File | 13_interface/0x4521dc_BattleViewWarriorSpritePlace.md |
| Status | written |
| Build order | 3 |
| Tracker | 1816 |
| Rules | UI U9.3 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (battle unit); ticks:i32@[ebp+0xc] (battle ticks the step takes, 0 for no move step; set to 0 here when the step mask gives no facing) |
| Returns | none |
| Reads | battle unit + 0x4 (u32 unit type), + 0x19 (i8 column in thirds of a square), + 0x1a (i8 row in thirds of a square), + 0x1d (u8 step mask), + 0x24 (ptr sprite); sprite + 0xe (i16 left), + 0x10 (i16 top), + 0x12 (i16 width), + 0x14 (i16 height); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540); 0x4a74a4:i32 step x of each facing (8 entries, 1/256 pixel); 0x4a74c4:i32 step y of each facing (8 entries, 1/256 pixel); 0x4a74e4:i32 frames per battle tick (2); 0x4aea00:battle script of the defenses (the address is stored only) |
| Writes | sprite + 0x30 (u16 frame set = facing, not for class 9), + 0x34 (ptr script = 0x4aea00, class 10 only), + 0x22 (u16 step x per frame), + 0x24 (u16 step y per frame); through the callees the sprite's state, script, place and depth and the changed area |
| Random | none |
| Calls | 0x4218de SpriteChangedAreaAddRectangle; 0x451cfc SpriteFacingOfStepMask; 0x4218ad SpriteStateSetAndScriptRestart; 0x451c64 SpritePlaceAtPointInSquareThirds; 0x45208e BattleViewWarriorDrawDepth; 0x4213ef SpriteDepthSetAndMoveInList |
| Called by | 0x42e5ab BattleUnitMoveStep; 0x452d33 BattleViewUnitSpritesCreate |
| Data | units.csv; battle_tables.json#tables.replay_steps; sprite_groups.json#animation |
| Tests |  |

## What it does

Places a battle unit's sprite for the battle view: adds its old rectangle to the changed area, sets its facing from the step mask and restarts its script (not for warheads; defenses get script 0x4aea00), and puts it at its point in square thirds (defenses one third further each way). It then sets the step per frame, the facing's table step / (ticks x 2), and the draw depth (0x45208e); with 0 ticks or no facing the step is 0 and the depth one less. A unit without a sprite is left alone.

## How it is used

Called by the battle moves 0x42e5ab while a replay is watched, with the ticks of a move or 0, and with 0 when the battle's sprites are made (0x452dd0).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x4521dc-0x4521e2
ptr unit = argument 1     # battle unit                          ; 0x4521e3
ptr sprite = ptr[unit + 0x24]                                    ; 0x4521e6
if sprite == 0, return     # jumps to the frame exit             ; 0x4521e9-0x4521eb
SpriteChangedAreaAddRectangle 0x4218de(sx16(i16[sprite + 0xe]), sx16(i16[sprite + 0x10]), sx16(i16[sprite + 0x12]), sx16(i16[sprite + 0x14]))     # the old rectangle: left, top, width, height ; 0x4521f1-0x452205
i32 facing = SpriteFacingOfStepMask 0x451cfc(zx8(u8[unit + 0x1d]))     # step mask; -1 for a mask with no facing ; 0x45220a-0x452215
if facing == -1                                                  ; 0x452217-0x45221a
    facing = 0                                                   ; 0x45221c
    argument 2 = 0     # no move step                            ; 0x45221e-0x452220
end
if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) != 9     # unit table byte 11, class 9: a warhead keeps its frame set and script ; 0x452223-0x452234
    u16[sprite + 0x30] = trunc16(facing)     # frame set (script variable 2) ; 0x452236
    SpriteStateSetAndScriptRestart 0x4218ad(sprite, 0, 1)     # state 0: placed ; 0x45223a-0x45223f
    if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 10     # class 10: a defense ; 0x452244-0x452255
        u32[sprite + 0x34] = 0x4aea00     # the defenses' battle script (address) ; 0x452257
    end
end
if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 10     # a defense ; 0x45225e-0x45226f
    SpritePlaceAtPointInSquareThirds 0x451c64(sprite, sx8(i8[unit + 0x19]) + 1, sx8(i8[unit + 0x1a]) + 1)     # one third of a square further each way ; 0x452271-0x452283
else
    SpritePlaceAtPointInSquareThirds 0x451c64(sprite, sx8(i8[unit + 0x19]), sx8(i8[unit + 0x1a]))     # column third, row third ; 0x452285-0x452290
end
if argument 2 != 0     # ticks of the move step                  ; 0x452295-0x452299
    i32 step_x = i32[0x4a74a4 + facing * 4]     # in 1/256 pixel; local [ebp-4] ; 0x45229b-0x4522a2
    i32 step_y = i32[0x4a74c4 + facing * 4]                      ; 0x4522a5
    i32 frames = argument 2 * i32[0x4a74e4] frames_per_battle_tick     # ticks x 2; signed, lower 32 bits kept ; 0x4522ac-0x4522af
    u16[sprite + 0x22] = trunc16(step_x / frames)     # step x per frame; signed, rounds toward zero, quotient kept ; 0x4522b6-0x4522bc
    u16[sprite + 0x24] = trunc16(step_y / frames)     # step y per frame; the same division ; 0x4522c0-0x4522c5
    SpriteDepthSetAndMoveInList 0x4213ef(sprite, BattleViewWarriorDrawDepth 0x45208e(unit))     # then jumps to the frame exit ; 0x4522c9-0x4522d6
else
    u16[sprite + 0x22] = 0                                       ; 0x4522d8
    u16[sprite + 0x24] = 0                                       ; 0x4522de
    SpriteDepthSetAndMoveInList 0x4213ef(sprite, BattleViewWarriorDrawDepth 0x45208e(unit) - 1)     # a unit standing still: one less ; 0x4522e4-0x4522ed
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8         ; 0x4522f2-0x4522f7
```
