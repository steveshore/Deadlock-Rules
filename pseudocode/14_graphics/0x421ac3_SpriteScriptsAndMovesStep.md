# 0x421ac3 SpriteScriptsAndMovesStep
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421ac3 |
| Name | SpriteScriptsAndMovesStep |
| Range | 0x421ac3-0x421e66 931 sha256:17737bd9280654feceb8edf2bd1bb719e2ca54fe6e5c0f06e09e2d6e1d34d142 |
| System | 14 |
| File | 14_graphics/0x421ac3_SpriteScriptsAndMovesStep.md |
| Status | written |
| Build order | 4 |
| Tracker | 752 |
| Rules | Assets: audio; UI U10.1 |
| Arguments | stdcall ret 4; steps:i32@[ebp+8] (animation steps to run for each sprite; every caller passes 1) |
| Returns | none |
| Reads | 0x4bce88:ptr sprite_list_head (first sprite of the moving-sprite list); sprite +0x0:u8 flags (4 drawn), +0x6:i32 x x 256, +0xa:i32 y x 256, +0xe:i16 left, +0x10:i16 top, +0x12:i16 width, +0x14:i16 height, +0x16:ptr current frame record, +0x1a:ptr frame list, +0x1e:u16 wait, +0x22:i16 step across, +0x24:i16 step down, +0x2a:i16 move delay, +0x2c + 2 x n:u16 script variable n (0 to 3 used: +0x2c, +0x2e, +0x30, +0x32), +0x34:ptr script pointer, +0x38:ptr next sprite; frame record +0:i16 hot spot x, +2:i16 hot spot y, +4:i16 width, +6:i16 height; script entries (16-bit values and 32-bit addresses in the script data 0x4adc20-0x4aebfc, reached through +0x34) |
| Writes | sprite +0x1e:u16 wait (opcodes 9 and 10; frames through SpriteFrameSet 0x421a1d); +0x2c + 2 x n:u16 script variables (opcodes 3, 6, 7); +0x34:ptr script pointer; +0x2a:u16 move delay (counted down); +0x6:i32 x x 256 and +0xa:i32 y x 256 (moved by the steps); +0x16:ptr current frame record through SpriteFrameSet 0x421a1d; the changed area 0x4bce78 through SpriteChangedAreaAddRectangle 0x4218de; the moving-sprite list and free chain through 0x421841 (end 16-bit value) |
| Random | first generator xN @0x421d17 loop |
| Calls | 0x421a1d SpriteFrameSet; 0x4216e5 SpriteScriptSwitchOnVariable; 0x440696 FirstGeneratorNext; 0x4218de SpriteChangedAreaAddRectangle; 0x421841 SpriteFreeWithAttachedSprites; 0x44eda3 SoundEffectPlayCentered; 0x44f6c5 SoundEffectStopByNumber |
| Called by | 0x44ab03 SettlementViewAnimationTick; 0x44ac60 SettlementViewSpritesCreate; 0x44b346 BattleViewSetUpForReplayedBattle; 0x452f95 BattleReplayFrameStep; 0x453013 BattleReplayRunToEndButton |
| Data | sprite_groups.json#animation |
| Tests | T3-0x421ac3-01 |

## What it does

Runs the animation step of every live sprite (flag 4) of the moving-sprite list, head to tail, steps times: when the sprite has a script its wait +0x1e counts down by one and, at 0 or below (signed), script entries run until a frame entry, a frame step (opcodes 4 and 5), a wait (9, 10), an end (8) or a null script pointer ends the step, and the pointer is stored back; then, unless its move delay +0x2a is above 0 (then counted down), a sprite with a step +0x22 or +0x24 moves by it in 1/256 pixel and its old and new rectangles go to the changed area. The opcodes are those of UI .265465; the jump table 0x421b5a maps 16-bit values 0x8001-0x800b to cases 1-11 and 0x8000 to nothing.

## How it is used

Draw order: one first-generator draw (FirstGeneratorNext 0x440696 at 0x421d17) for each random 16-bit value (opcode 7) the scripts run, in list order (head to tail, by depth) and in script order within a sprite, for each of the steps; the callees draw nothing (SoundEffectPlayCentered 0x44eda3 is given only sound 18, SpriteFrameSet, SpriteScriptSwitchOnVariable, SpriteChangedAreaAddRectangle, SoundEffectStopByNumber and 0x421841 make no draw). Called once per animation tick with 1 step by the settlement view and battle view ticks (pushes at 0x44ab1e, 0x44ae95, 0x44b417, 0x452fd3, 0x453047).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x20; push ebx; push esi; push edi ; 0x421ac3-0x421acb
ptr sprite = u32[0x4bce88]     # u32[0x4bce88] sprite_list_head: the first sprite of the moving-sprite list ; 0x421acc
while sprite != 0     # also tested at the end of each pass, 0x421e55 ; 0x421ad2-0x421ad4
    ptr next_sprite = u32[sprite + 0x38]     # read before the script runs: an end 16-bit value (8) frees the sprite and the sprites attached to it ; 0x421ada-0x421add
    if (u8[sprite + 0x0] & 4) != 0     # flag 4: drawn (a live sprite); a cleared slot has 0 ; 0x421ae0-0x421ae3
        u16 sprite_freed = 0                                 ; 0x421ae9
        i32 steps_left = argument 1     # steps; every caller passes 1 ; 0x421aef-0x421af2
        while steps_left > 0 (signed) and sprite_freed == 0     # jumped into at its test from 0x421af2 ; 0x421e43-0x421e4c
            ptr script = u32[sprite + 0x34]     # the script pointer ; 0x421af7-0x421afa
            if script != 0                                   ; 0x421afd-0x421aff
                u16[sprite + 0x1e] = trunc16(u16[sprite + 0x1e] - 1)     # the wait counts down ; 0x421b05
                if i16[sprite + 0x1e] <= 0 (signed)     # the wait is over: run entries ; 0x421b09-0x421b10
                    u16 step_ended = 0                       ; 0x421b16-0x421b1c
                    while script != 0 and step_ended == 0     # jumped into at its test from 0x421b1c; every opcode case below goes back to it ; 0x421db5-0x421dc0
                        u16 word = u16[script]     # the next script entry ; 0x421b21-0x421b24
                        script = script + 2                  ; 0x421b27
                        if (word & 0x8000) == 0     # bit 15 clear: a frame number 0 to 32,767 ; 0x421b2b-0x421b2e
                            SpriteFrameSet 0x421a1d(sprite, sx16(word))     # shows the frame and sets the wait to the frame delay +0x20 ; 0x421b30-0x421b35
                            step_ended = 1     # jumps to 0x421db5 ; 0x421b3a-0x421b40
                        else
                            u32 opcode = word & 0xff     # bits 8 to 14 are not looked at, so 0x8001 and 0x9001 are both opcode 1 ; 0x421b45
                            if opcode > 0xb (unsigned), nothing     # 0x800c and up do nothing; jumps to 0x421db5 ; 0x421b4a-0x421b4d
                            switch opcode     # jump table 0x421b5a (12 entries; case 0, the 16-bit value 0x8000, goes straight to 0x421db5 and does nothing) ; 0x421b53
                            case 1     # jump: the script continues at the 32-bit address that follows ; 0x421b8a
                                script = u32[script]     # jumps to 0x421db5 ; 0x421b8d-0x421b92
                            case 2     # switch on a variable through the table of addresses after the variable 16-bit value ; 0x421b97
                                i16 variable = i16[script]   ; 0x421b9a
                                script = script + 2          ; 0x421b9d
                                SpriteScriptSwitchOnVariable 0x4216e5(address of script, sx16(i16[sprite + 0x2c + sx16(variable) * 2]))     # script = table entry number (the variable's value); no bounds check; jumps to 0x421db5 ; 0x421ba1-0x421bb3
                            case 3     # count a variable down and jump while it was not 0 ; 0x421bb8
                                script = script + 2          ; 0x421bbb
                                i16 variable = i16[script - 2]     # the variable 16-bit value (read through the pointer kept from before the add) ; 0x421bbf
                                ptr target_address = script  ; 0x421bc2
                                script = script + 4          ; 0x421bc5
                                ptr target = u32[target_address]     # the 32-bit jump address ; 0x421bc9
                                if u16[sprite + 0x2c + sx16(variable) * 2] != 0     # when it is 0 the script goes on after the address (jumps to 0x421db5) ; 0x421bcb-0x421bd4
                                    u16[sprite + 0x2c + sx16(variable) * 2] = trunc16(u16[sprite + 0x2c + sx16(variable) * 2] - 1) ; 0x421bda-0x421bdd
                                    script = target     # jumps to 0x421db5 ; 0x421be2-0x421be5
                                end
                            case 4     # step the shown frame back by one inside lowest to highest (wrapping), toward the variable's value ; 0x421bea
                                script = script + 2          ; 0x421bed
                                i16 variable = i16[script - 2]     # 16-bit value 1: the variable number ; 0x421bf1
                                ptr word_address = script    ; 0x421bf4
                                script = script + 2          ; 0x421bf7
                                i16 lowest_frame = i16[word_address]     # 16-bit value 2 ; 0x421bfb
                                word_address = script        ; 0x421bfe
                                script = script + 2          ; 0x421c01
                                i16 highest_frame = i16[word_address]     # 16-bit value 3 ; 0x421c05-0x421c08
                                word_address = script        ; 0x421c0c
                                script = script + 4          ; 0x421c0f
                                ptr target = u32[word_address]     # the 32-bit address to continue at after a step ; 0x421c13-0x421c15
                                i32 shown_frame = (u32[sprite + 0x16] - u32[sprite + 0x1a]) / 16     # current frame record less the frame list, in 16-byte records; signed, rounds toward zero (15 added to a negative difference before the shift right) ; 0x421c18-0x421c25
                                if trunc16(shown_frame) != u16[sprite + 0x2c + sx16(variable) * 2]     # equal: nothing, the script goes on after the address (jumps to 0x421db5) ; 0x421c28-0x421c30
                                    if lowest_frame == trunc16(shown_frame)      ; 0x421c36-0x421c39
                                        i32 new_frame = sx16(highest_frame)     # wraps from the lowest to the highest; jumps to 0x421c45 ; 0x421c3b-0x421c3f
                                    else
                                        new_frame = sx16(trunc16(shown_frame)) - 1      ; 0x421c41-0x421c44
                                    end
                                    SpriteFrameSet 0x421a1d(sprite, new_frame)       ; 0x421c45-0x421c47
                                    script = target          ; 0x421c4c-0x421c4f
                                    step_ended = 1     # jumps to 0x421db5 ; 0x421c52-0x421c58
                                end
                            case 5     # step the shown frame forward by one inside lowest to highest (wrapping), toward the variable's value ; 0x421c5d
                                script = script + 2          ; 0x421c60
                                i16 variable = i16[script - 2]     # 16-bit value 1: the variable number ; 0x421c64
                                ptr word_address = script    ; 0x421c67
                                script = script + 2          ; 0x421c6a
                                i16 lowest_frame = i16[word_address]     # 16-bit value 2 ; 0x421c6e
                                word_address = script        ; 0x421c71
                                script = script + 2          ; 0x421c74
                                i16 highest_frame = i16[word_address]     # 16-bit value 3 ; 0x421c78-0x421c7b
                                word_address = script        ; 0x421c7f
                                script = script + 4          ; 0x421c82
                                ptr target = u32[word_address]     # the 32-bit address to continue at after a step ; 0x421c86-0x421c88
                                i32 shown_frame = (u32[sprite + 0x16] - u32[sprite + 0x1a]) / 16     # in 16-byte records; signed, rounds toward zero (15 added to a negative difference before the shift right) ; 0x421c8b-0x421c98
                                if trunc16(shown_frame) != u16[sprite + 0x2c + sx16(variable) * 2]     # equal: nothing, the script goes on after the address (jumps to 0x421db5) ; 0x421c9b-0x421ca3
                                    if trunc16(shown_frame) == highest_frame     ; 0x421ca9-0x421cad
                                        i32 new_frame = sx16(lowest_frame)     # wraps from the highest to the lowest; jumps to 0x421cb8 ; 0x421caf-0x421cb2
                                    else
                                        new_frame = sx16(trunc16(shown_frame)) + 1      ; 0x421cb4-0x421cb7
                                    end
                                    SpriteFrameSet 0x421a1d(sprite, new_frame)       ; 0x421cb8-0x421cba
                                    script = target          ; 0x421cbf-0x421cc2
                                    step_ended = 1     # jumps to 0x421db5 ; 0x421cc5-0x421ccb
                                end
                            case 6     # set a variable ; 0x421cd0
                                script = script + 2          ; 0x421cd3
                                i16 variable = i16[script - 2]     # 16-bit value 1: the variable number ; 0x421cd7
                                ptr word_address = script    ; 0x421cda
                                script = script + 2          ; 0x421cdd
                                u16 value = u16[word_address]     # 16-bit value 2 ; 0x421ce1
                                u16[sprite + 0x2c + sx16(variable) * 2] = value     # jumps to 0x421db5 ; 0x421ce4-0x421cec
                            case 7     # set a variable to a random number from lowest to highest ; 0x421cf1
                                script = script + 2          ; 0x421cf4
                                i16 variable = i16[script - 2]     # 16-bit value 1: the variable number ; 0x421cf8-0x421cfb
                                ptr word_address = script    ; 0x421cff
                                script = script + 2          ; 0x421d02
                                i16 lowest = i16[word_address]     # 16-bit value 2 ; 0x421d06
                                word_address = script        ; 0x421d09
                                script = script + 2          ; 0x421d0c
                                i16 highest = i16[word_address]     # 16-bit value 3 ; 0x421d10-0x421d13
                                u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x421d17
                                u32 span = sx16(highest) - sx16(lowest) + 1     # a span of 0 (highest = lowest - 1) would stop the program with a divide fault ; 0x421d1c-0x421d26
                                u32 remainder = draw mod span     # unsigned division of the 64-bit number 0:draw by span, the remainder kept ; 0x421d28-0x421d2a
                                u16[sprite + 0x2c + sx16(variable) * 2] = trunc16(lowest + remainder)     # jumps to 0x421db5 ; 0x421d2c-0x421d38
                            case 8     # end: the sprite is freed ; 0x421d3a
                                SpriteChangedAreaAddRectangle 0x4218de(sx16(i16[sprite + 0xe]), sx16(i16[sprite + 0x10]), sx16(i16[sprite + 0x12]), sx16(i16[sprite + 0x14]))     # the sprite's rectangle: left, top, width, height ; 0x421d3e-0x421d4e
                                SpriteFreeWithAttachedSprites 0x421841(sprite)     # lot1's routine: frees the sprite (adds its rectangle to the changed area again, unlinks it, clears its slot) and then every sprite attached to it ; 0x421d53-0x421d54
                                step_ended = 1               ; 0x421d59
                                sprite_freed = 1     # no further step for this slot; jumps to 0x421db5 ; 0x421d5f-0x421d65
                            case 9     # wait n ; 0x421d67
                                u16[sprite + 0x1e] = u16[script]     # the wait = the 16-bit value that follows ; 0x421d6a-0x421d6d
                                script = script + 2          ; 0x421d71
                                step_ended = 1     # jumps to 0x421db5 ; 0x421d75-0x421d7b
                            case 10     # wait the value of a variable ; 0x421d7d
                                script = script + 2          ; 0x421d80
                                i16 variable = i16[script - 2]     # the variable number ; 0x421d84
                                if variable > 0 (signed)     # variable 0 or a negative number: nothing at all, the script goes on (jumps to 0x421db5) ; 0x421d87-0x421d8a
                                    u16[sprite + 0x1e] = u16[sprite + 0x2c + sx16(variable) * 2]     # the wait = the variable ; 0x421d8c-0x421d94
                                    step_ended = 1     # jumps to 0x421db5 ; 0x421d98-0x421d9e
                                end
                            case 11     # a sound: the defenses' test fire in the settlement view; no operand 16-bit value ; 0x421da0
                                SoundEffectPlayCentered 0x44eda3(0x12)     # sound 18 frt1, centered, normal speed ; 0x421da0-0x421da2
                                SoundEffectStopByNumber 0x44f6c5(0x35)     # stops sound 53 (birds) ; 0x421da7-0x421da9
                                SoundEffectStopByNumber 0x44f6c5(0x36)     # stops sound 54 (birds); falls through to 0x421db5 ; 0x421dae-0x421db0
                            end
                        end
                    end
                    u32[sprite + 0x34] = script     # the script pointer is stored back, also into the slot an end 16-bit value has just freed and cleared ; 0x421dc6-0x421dc9
                end
            end
            # the move part, run for every step, with or without a script
            if i16[sprite + 0x2a] > 0 (signed)     # move delay ; 0x421dcc-0x421dd1
                u16[sprite + 0x2a] = trunc16(u16[sprite + 0x2a] - 1)     # jumps to 0x421e42 ; 0x421dd3-0x421dd7
            else
                if u16[sprite + 0x22] != 0 or u16[sprite + 0x24] != 0     # a step across or down ; 0x421dd9-0x421de5
                    SpriteChangedAreaAddRectangle 0x4218de(sx16(i16[sprite + 0xe]), sx16(i16[sprite + 0x10]), sx16(i16[sprite + 0x12]), sx16(i16[sprite + 0x14]))     # the old rectangle: left, top, width, height ; 0x421de7-0x421dfb
                    i32[sprite + 0x6] = i32[sprite + 0x6] + sx16(i16[sprite + 0x22])     # x in 1/256 pixel (wraps) ; 0x421e00-0x421e04
                    i32[sprite + 0xa] = i32[sprite + 0xa] + sx16(i16[sprite + 0x24])     # y in 1/256 pixel (wraps) ; 0x421e07-0x421e0b
                    ptr frame = u32[sprite + 0x16]     # the current frame record ; 0x421e0e
                    i32 height = sx16(i16[frame + 0x6])      ; 0x421e11-0x421e15
                    i32 width = sx16(i16[frame + 0x4])       ; 0x421e16-0x421e1d
                    i32 top = (i32[sprite + 0xa] >> 8) + sx16(i16[frame + 0x2])     # y in pixels (shift right, rounds toward minus infinity) plus the hot spot y ; 0x421e1e-0x421e2d
                    i32 left = (i32[sprite + 0x6] >> 8) + sx16(i16[frame + 0x0])     # x in pixels (shift right, rounds toward minus infinity) plus the hot spot x ; 0x421e2e-0x421e3c
                    SpriteChangedAreaAddRectangle 0x4218de(left, top, width, height)     # the new rectangle; the sprite's rectangle 16-bit values +0xe to +0x14 are left for the draw ; 0x421e3d
                end
            end
            steps_left = steps_left - 1                      ; 0x421e42
        end
    end
    sprite = next_sprite                                     ; 0x421e52-0x421e57
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4 ; 0x421e5d-0x421e63
```
