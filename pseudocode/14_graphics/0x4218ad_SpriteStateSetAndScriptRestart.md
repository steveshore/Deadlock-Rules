# 0x4218ad SpriteStateSetAndScriptRestart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4218ad |
| Name | SpriteStateSetAndScriptRestart |
| Range | 0x4218ad-0x4218dd 48 sha256:bad4e4ae942d94c0497a7a3d74c66c29eb6c8c990a28ab746e4c940f3d88a11d |
| System | 14 |
| File | 14_graphics/0x4218ad_SpriteStateSetAndScriptRestart.md |
| Status | written |
| Build order | 0 |
| Tracker | 744 |
| Rules | P5 |
| Arguments | stdcall ret 0xc; sprite:ptr@[ebp+8] (moving-sprite record); state:u16@[ebp+0xc] (script variable 0: for battle units 0 placed, 1 firing, 2 destroyed; for colonist figures 0 worker, 1 unhappy); restart:u16@[ebp+0x10] (nonzero restarts the script; every caller passes 1) |
| Returns | none |
| Reads | sprite +0x2:i16 group; 0x479474:ptr group table 0x479470 entry +4, the group's script (12-byte entries, indexed by group) |
| Writes | sprite +0x2c:u16 script variable 0 (state); sprite +0x34:ptr script pointer; sprite +0x1e:u16 wait (1) |
| Random | none |
| Calls | none |
| Called by | 0x421569 SpritePlaceAndDraw; 0x42d7ae BattleWarheadTargetChoiceAndDetonation; 0x44ab43 SettlementViewBuildingColonistFiguresPlace; 0x451f44 SettlementRoadTrafficSpritePlace; 0x4521dc BattleViewWarriorSpritePlace; 0x452b50 SoundEffectBattleUnitDeath |
| Data | sprite_groups.json#groups |
| Tests |  |

## What it does

Sets a sprite's script variable 0 (+0x2c) to the state; when restart is not 0 it also starts the sprite's group script again from its beginning (group table 0x479470 entry + 4 by the group 16-bit value +2) with a wait of 1, so the script runs at the next animation step. The group's own script is used even for a sprite that was given another (the battle defenses' 0x4aea00 is put back by the caller afterwards).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4218ad-0x4218ae
ptr sprite = argument 1                                          ; 0x4218b0
u16 state = u16 argument 2                                       ; 0x4218b3
u16[sprite + 0x2c] = state     # script variable 0                ; 0x4218b7
if u16 argument 3 != 0     # restart                             ; 0x4218bb-0x4218c0
    i32 group = sx16(i16[sprite + 0x2])                          ; 0x4218c2
    u32[sprite + 0x34] = u32[0x479474 + group * 12]     # the group's script (group table 0x479470, entry + 4) ; 0x4218c6-0x4218d0
    u16[sprite + 0x1e] = 1     # wait 1: the script runs at the next step ; 0x4218d3
end
frame pop ebp; ret 0xc                                           ; 0x4218d9-0x4218da
```
