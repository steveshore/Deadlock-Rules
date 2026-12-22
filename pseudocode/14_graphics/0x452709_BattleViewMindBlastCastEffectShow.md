# 0x452709 BattleViewMindBlastCastEffectShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452709 |
| Name | BattleViewMindBlastCastEffectShow |
| Range | 0x452709-0x452778 111 sha256:85906398aba14859e4b0f5c42aa5dc69c49f33f80d618c4764323829f8ee7bb9 |
| System | 14 |
| File | 14_graphics/0x452709_BattleViewMindBlastCastEffectShow.md |
| Status | written |
| Build order | 4 |
| Tracker | 1821 |
| Rules | Assets: Effects |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record of the casting unit; 0 does nothing) |
| Returns | none |
| Reads | unit +0x17:u8 alive, +0x24:ptr sprite; unit sprite +0x4:i16 depth, +0xe:i16 window x; 0x4bce8c:address moving-sprite slots (the address is used as a number to get the unit sprite's slot number) |
| Writes | effect sprite +0x0:u16 flags \| 0x10 (attached), +0x32:u16 parent slot (the unit sprite's slot number), +0x4 depth (the unit sprite's depth + 1, through SpriteDepthSetAndMoveInList 0x4213ef); a new sprite of group 278 through SpriteCreateFromGroup 0x421790; the changed area 0x4bce78 through 0x4213ef; a sound channel through SoundEffectPlayAtRandomPitch 0x44edba |
| Random | none |
| Calls | 0x452074 SoundPanFromViewX; 0x44edba SoundEffectPlayAtRandomPitch; 0x421790 SpriteCreateFromGroup; 0x4213ef SpriteDepthSetAndMoveInList |
| Called by | 0x42eaec BattleUnitFireStep |
| Data | sprite_groups.json#groups; audio_video.json#tables.sound_files |
| Tests |  |

## What it does

Shows the Mind Blast cast on a watched battle's casting unit: when the unit is given, has a sprite (+0x24) and is alive (+0x17), it plays sound 32 (mindblas) panned by the sprite's window x (0x452074) at a random pitch, then makes a sprite of group 278 (Mind Blast cast) and attaches it to the unit's sprite (flag 0x10, +0x32 = the unit sprite's slot), one deeper than it. When no sprite slot is free the sound still plays.

## How it is used

Called by the fire step 0x42eaec (at 0x42ebfe) in a watched battle (0x478f44 not 0) when Mind Blast applies to the shooter. Draw order: this routine draws nothing itself; its one draw is the first generator draw of its callee SoundEffectPlayAtRandomPitch 0x44edba (at 0x44edc2), before the sprite is made.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                     ; 0x452709-0x45270c
ptr unit = argument 1     # battle unit record of the caster  ; 0x45270d
if unit != 0 and u32[unit + 0x24] != 0 and u8[unit + 0x17] != 0     # has a sprite and is alive ; 0x452710-0x45271e
    ptr unit_sprite = u32[unit + 0x24]                       ; 0x452720
    i32 pan = SoundPanFromViewX 0x452074(sx16(i16[unit_sprite + 0xe]))     # window x of the unit's sprite ; 0x452723-0x452728
    SoundEffectPlayAtRandomPitch 0x44edba(32, pan)     # sound 32, mindblas ; 0x45272d-0x452730
    ptr effect = SpriteCreateFromGroup 0x421790(0x116, 0, 0, 0)     # group 278, Mind Blast cast, at 0, 0, the group's script ; 0x452735-0x452740
    if effect != 0     # 0 when no slot is free               ; 0x452745-0x452747
        u16[effect + 0x32] = trunc16((u32[unit + 0x24] - 0x4bce8c) / 64)     # parent: the unit sprite's slot number; signed division, rounds toward zero ; 0x452749-0x45275c
        u16[effect + 0x0] = u16[effect + 0x0] | 0x10     # attached: drawn at the parent's place, with its frame set ; 0x452760
        SpriteDepthSetAndMoveInList 0x4213ef(effect, sx16(i16[u32[unit + 0x24] + 0x4]) + 1)     # one deeper than the unit's sprite ; 0x452764-0x45276e
    end
end
frame pop ebx; pop ebp; ret 4                                ; 0x452773-0x452775
```
