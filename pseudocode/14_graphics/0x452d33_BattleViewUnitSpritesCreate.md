# 0x452d33 BattleViewUnitSpritesCreate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x452d33 |
| Name | BattleViewUnitSpritesCreate |
| Range | 0x452d33-0x452de5 178 sha256:3c5b0ed8e847d2d03e87d045cc78cb2af7a5dd065acfaed6023df4af8a2f58c4 |
| System | 14 |
| File | 14_graphics/0x452d33_BattleViewUnitSpritesCreate.md |
| Status | written |
| Build order | 4 |
| Tracker | 1832 |
| Rules | Assets: Units - battle |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x57e834:ptr replayed battle record; replayed battle record +0x58:ptr first battle unit; each battle unit +0x4:u32 unit type, +0x18:u8 side (player number), +0x30:ptr next battle unit; 0x498540:address unit table, 24-byte records by unit type (the address is used as a number): + 0x4 i16 battle group, + 0xb i8 class; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c) |
| Writes | each battle unit +0x24:ptr sprite (only when a sprite was made); the new sprites through SpriteCreateFromGroup 0x421790 and their place, facing, state and depth through 0x4521dc |
| Random | none |
| Calls | 0x424132 JuggernautRaceValueOfBattleUnit; 0x4240f3 BerserkRaceValueOfBattleUnit; 0x421790 SpriteCreateFromGroup; 0x4521dc BattleViewWarriorSpritePlace |
| Called by | 0x44b346 BattleViewSetUpForReplayedBattle |
| Data | units.csv; sprite_groups.json#groups |
| Tests |  |

## What it does

Gives every battle unit of the replayed battle (0x57e834, list from +0x58, next +0x30) its battle sprite: the group is the unit type's battle group (unit table +4) plus the owner's race unless the type's class is 9 or 10; under Juggernaut (0x424132 not 0) it is unit type + 273 instead, else under Berserk (0x4240f3 not 0) unit type + 269. The sprite is made at 0, 0 with its group's script, stored at +0x24 and placed by 0x4521dc(unit, 0); when no slot is free, +0x24 keeps what it held and the unit is not placed.

## How it is used

Called once by the watched-battle set-up 0x44b346 after the moving-sprite list is emptied (0x4216fb), before the first animation step (UI .83838). Nothing is done when no battle is replayed (0x57e834 is 0).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi ; 0x452d33-0x452d38
if u32[0x57e834] != 0     # replayed battle record          ; 0x452d39-0x452d40
    ptr unit = u32[u32[0x57e834] + 0x58]     # first battle unit ; 0x452d46-0x452d4b
    if unit != 0                                             ; 0x452d4e-0x452d50
        while unit != 0     # tested at the end of each pass; the first pass always runs ; 0x452d56
            ptr unit_record = 0x498540 + u32[unit + 0x4] * 24     # unit table record of the unit type (wraps) ; 0x452d56-0x452d5f
            i32 group = sx16(i16[unit_record + 0x4])     # the type's battle group (first race) ; 0x452d65
            if sx8(i8[unit_record + 0xb]) != 10 and sx8(i8[unit_record + 0xb]) != 9     # class: not 10 or 9 ; 0x452d69-0x452d79
                group = group + sx8(i8[0x4ed50e + zx8(u8[unit + 0x18]) * 0x25e])     # + the owner's race (player records + 2); the multiply keeps the lower 32 bits ; 0x452d7b-0x452d8e
            end
            if JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0 ; 0x452d90-0x452d98
                group = u32[unit + 0x4] + 0x111     # unit type + 273: groups 274 to 277 ; 0x452d9a-0x452da3
            else if BerserkRaceValueOfBattleUnit 0x4240f3(unit) != 0 ; 0x452da5-0x452dad
                group = u32[unit + 0x4] + 0x10d     # unit type + 269: groups 270 to 273 ; 0x452daf-0x452db2
            end
            ptr unit_sprite = SpriteCreateFromGroup 0x421790(group, 0, 0, 0)     # at 0, 0, the group's script ; 0x452db8-0x452dc4
            if unit_sprite != 0     # 0 when no slot is free: +0x24 then keeps what it held ; 0x452dc6-0x452dc8
                u32[unit + 0x24] = unit_sprite                   ; 0x452dca
                BattleViewWarriorSpritePlace 0x4521dc(unit, 0)     # places the unit's sprite at its cell, with its facing and state 0; 0: no move step ; 0x452dcd-0x452dd0
            end
            unit = u32[unit + 0x30]     # next battle unit        ; 0x452dd5-0x452dda
        end
    end
end
frame pop edi; pop esi; pop ebx; pop ebp; ret                ; 0x452de0-0x452de4
```
