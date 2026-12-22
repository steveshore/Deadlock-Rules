# 0x421790 SpriteCreateFromGroup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x421790 |
| Name | SpriteCreateFromGroup |
| Range | 0x421790-0x421841 177 sha256:ca507a3c4862a3e56ce05782d91124e1ccfc2a939800f05258130084aa566e64 |
| System | 14 |
| File | 14_graphics/0x421790_SpriteCreateFromGroup.md |
| Status | written |
| Build order | 1 |
| Tracker | 742 |
| Rules | Assets |
| Arguments | stdcall ret 0x10; group:i32@[ebp+8] (sprite group 0 to 292); x:i32@[ebp+0xc] (pixels in the map-area window; callers that place the sprite afterwards with 0x451c64 pass 0); y:i32@[ebp+0x10] (pixels); script:ptr@[ebp+0x14] (animation script, 0 for the group's own; every one of the 13 calls passes 0) |
| Returns | ptr@eax the new moving-sprite record (64 bytes in 0x4bce8c-0x4bf40c), or 0 when the group is outside 0 to 292 or no slot is free |
| Reads | 0x479470:address sprite group table, 12-byte entries by group: + 0 ptr frame list, + 4 ptr animation script, + 8 u16 frame delay, + 0xa u16 flags; 0x4bce8c:address moving-sprite slots (the address is used as a number, to find the slot number) |
| Writes | sprite +0x0:u16 flags (group flags \| 4, drawn); +0x2:u16 group; +0x4:u16 depth (1); +0x6:u32 x x 256; +0xa:u32 y x 256; +0x16:ptr current frame record (the list's first); +0x1a:ptr frame list; +0x1e:u16 wait (1); +0x20:u16 frame delay; +0x2a:u16 move delay (0); +0x32:u16 own slot number 0 to 149; +0x34:ptr script |
| Random | none |
| Calls | 0x421288 SpriteSlotTakeAndInsertByDepth |
| Called by | 0x44ab43 SettlementViewBuildingColonistFiguresPlace; 0x44ac60 SettlementViewSpritesCreate; 0x451f0a SettlementRoadTrafficMoverAdd; 0x45232f SoundEffectBattleUnitFire; 0x45254c BattleExplosionMake; 0x4525df SoundEffectBattleUnitHit; 0x452709 BattleViewMindBlastCastEffectShow; 0x452778 BattleViewMindControlCastEffectShow; 0x452a38 SoundEffectBattleJuggernautBuildingHit; 0x452ab9 BattleViewBuildingHitEffectShow; 0x452b50 SoundEffectBattleUnitDeath; 0x452d33 BattleViewUnitSpritesCreate |
| Data | sprite_groups.json#group_table; sprite_groups.json#groups |
| Tests |  |

## What it does

Makes a moving sprite of a group (0 to 292, table 0x479470): takes a free slot linked in at depth 1 (SpriteSlotTakeAndInsertByDepth 0x421288) and fills its flags (the group's flag 16-bit value | 4), group, depth 1, x and y x 256, the group's frame list as list and current frame, wait 1, the group's frame delay, move delay 0, the script (the one given, else the group's) and its own slot number. The other fields keep the 0 the slot was cleared to when it was freed or set up.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x421790-0x421795
i32 group = argument 1                                       ; 0x421796
if group < 0 (signed) or group >= 0x125 (signed), return 0     # only groups 0 to 292 exist; jumps to 0x421838 ; 0x421799-0x4217a7, 0x421838
ptr group_entry = 0x479470 + group * 12     # sprite group table 0x479470, 12-byte entries ; 0x4217ad-0x4217b5
ptr sprite = SpriteSlotTakeAndInsertByDepth 0x421288(1)     # a free slot linked in at depth 1 ; 0x4217bb-0x4217c2
if sprite == 0, return 0     # no free slot (the last one is never taken); jumps to 0x421838 ; 0x4217c4-0x4217c6, 0x421838
u16[sprite + 0x0] = u16[group_entry + 0xa] | 4     # flags: the group's flag 16-bit value, and 4 (drawn) ; 0x4217c8-0x4217d0
u16[sprite + 0x2] = trunc16(group)                           ; 0x4217d3
u16[sprite + 0x4] = 1     # depth, as the slot was linked in ; 0x4217d7
u32[sprite + 0x6] = argument 2 << 8     # x in 1/256 pixel (wraps) ; 0x4217dd-0x4217e3
u32[sprite + 0xa] = argument 3 << 8     # y in 1/256 pixel (wraps) ; 0x4217e6-0x4217ec
u32[sprite + 0x16] = u32[group_entry + 0x0]     # the current frame: the first record of the group's frame list ; 0x4217ef-0x4217f1
u32[sprite + 0x1a] = u32[group_entry + 0x0]     # the frame list ; 0x4217f4-0x4217f6
u16[sprite + 0x1e] = 1     # wait: the script runs at the next animation step ; 0x4217f9
u16[sprite + 0x2a] = 0     # move delay                       ; 0x4217ff
u16[sprite + 0x20] = u16[group_entry + 0x8]     # frame delay of the group ; 0x421805-0x421809
if argument 4 != 0     # a script given                        ; 0x42180d-0x421811
    u32[sprite + 0x34] = argument 4     # jumps to 0x42181b    ; 0x421813-0x421816, 0x42181b
else
    u32[sprite + 0x34] = u32[group_entry + 0x4]     # the group's script (may be 0) ; 0x421818-0x42181b
end
u16[sprite + 0x32] = trunc16((sprite - 0x4bce8c) / 64)     # its own slot number in the slots 0x4bce8c; signed division, rounds toward zero ; 0x42181e-0x421830
return sprite     # jumps to 0x42183a                         ; 0x421834-0x421836
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10           ; 0x42183a-0x42183e
```
