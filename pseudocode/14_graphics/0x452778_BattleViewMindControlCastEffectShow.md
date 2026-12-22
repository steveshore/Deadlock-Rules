# 0x452778 BattleViewMindControlCastEffectShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452778 |
| Name | BattleViewMindControlCastEffectShow |
| Range | 0x452778-0x4527e7 111 sha256:d01856d91cbf6a70af8d52daadf68c4a2e00e182705fde378f7de31fdb8d5f87 |
| System | 14 |
| File | 14_graphics/0x452778_BattleViewMindControlCastEffectShow.md |
| Status | written |
| Build order | 4 |
| Tracker | 1822 |
| Rules | Assets: Effects |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record of the casting unit; 0 does nothing) |
| Returns | none |
| Reads | unit +0x17:u8 alive, +0x24:ptr sprite; unit sprite +0x4:i16 depth, +0xe:i16 window x; 0x4bce8c:address moving-sprite slots (the address is used as a number to get the unit sprite's slot number) |
| Writes | effect sprite +0x0:u16 flags \| 0x10 (attached), +0x32:u16 parent slot (the unit sprite's slot number), +0x4 depth (the unit sprite's depth + 1, through SpriteDepthSetAndMoveInList 0x4213ef); a new sprite of group 280 through SpriteCreateFromGroup 0x421790; the changed area 0x4bce78 through 0x4213ef; a sound channel through SoundEffectPlayAtRandomPitch 0x44edba |
| Random | none |
| Calls | 0x452074 SoundPanFromViewX; 0x44edba SoundEffectPlayAtRandomPitch; 0x421790 SpriteCreateFromGroup; 0x4213ef SpriteDepthSetAndMoveInList |
| Called by | 0x42eaec BattleUnitFireStep |
| Data | sprite_groups.json#groups; audio_video.json#tables.sound_files |
| Tests |  |

## What it does

Shows the Mind Control cast on a watched battle's casting unit: when the unit is given, has a sprite (+0x24) and is alive (+0x17), it plays sound 33 (mindcons) panned by the sprite's window x (0x452074) at a random pitch, then makes a sprite of group 280 (Mind Control cast) and attaches it to the unit's sprite (flag 0x10, +0x32 = the unit sprite's slot), one deeper than it. When no sprite slot is free the sound still plays.

## How it is used

Called by the fire step 0x42eaec (at 0x42ec10) in a watched battle (0x478f44 not 0) when Mind Control applies to the shooter. Draw order: this routine draws nothing itself; its one draw is the first generator draw of its callee SoundEffectPlayAtRandomPitch 0x44edba (at 0x44edc2), before the sprite is made.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                     ; 0x452778-0x45277b
ptr unit = argument 1     # battle unit record of the caster  ; 0x45277c
if unit != 0 and u32[unit + 0x24] != 0 and u8[unit + 0x17] != 0     # has a sprite and is alive ; 0x45277f-0x45278d
    ptr unit_sprite = u32[unit + 0x24]                       ; 0x45278f
    i32 pan = SoundPanFromViewX 0x452074(sx16(i16[unit_sprite + 0xe]))     # window x of the unit's sprite ; 0x452792-0x452797
    SoundEffectPlayAtRandomPitch 0x44edba(33, pan)     # sound 33, mindcons ; 0x45279c-0x45279f
    ptr effect = SpriteCreateFromGroup 0x421790(0x118, 0, 0, 0)     # group 280, Mind Control cast, at 0, 0, the group's script ; 0x4527a4-0x4527af
    if effect != 0     # 0 when no slot is free               ; 0x4527b4-0x4527b6
        u16[effect + 0x32] = trunc16((u32[unit + 0x24] - 0x4bce8c) / 64)     # parent: the unit sprite's slot number; signed division, rounds toward zero ; 0x4527b8-0x4527cb
        u16[effect + 0x0] = u16[effect + 0x0] | 0x10     # attached: drawn at the parent's place, with its frame set ; 0x4527cf
        SpriteDepthSetAndMoveInList 0x4213ef(effect, sx16(i16[u32[unit + 0x24] + 0x4]) + 1)     # one deeper than the unit's sprite ; 0x4527d3-0x4527dd
    end
end
frame pop ebx; pop ebp; ret 4                                ; 0x4527e2-0x4527e4
```
