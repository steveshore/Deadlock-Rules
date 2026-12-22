# 0x43bc64 SpriteSetCombatPhaseLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43bc64 |
| Name | SpriteSetCombatPhaseLoad |
| Range | 0x43bc64-0x43be42 478 sha256:1c8fc542dd1ca829c4039d49cd3ff83cb94ccf8b2c42e60a8eba7aaca8c73146 |
| System | 14 |
| File | 14_graphics/0x43bc64_SpriteSetCombatPhaseLoad.md |
| Status | written |
| Build order | 5 |
| Tracker | 1280 |
| Rules | Assets: Units - battle; Effects |
| Arguments | cdecl; none |
| Returns | none (eax as the last call left it; no caller reads it) |
| Reads | 0x57e834:ptr replayed battle record (+0x58 first battle unit, +0x60 first battle building); 0x47f194-0x47f1c8:u32 fixed group list of 13 (93 to 100, 16, 12, 101, 102, 103); 0x47f1c8-0x47f1e0:u32 fixed group list of 6 (134, 135, 136, 137, 139, 140); 0x4979a8:i16 building table value + 4 picture group (40-byte rows from 0x4979a4, by building type); 0x498544:i16 unit table value + 4 battle picture group (24-byte rows from 0x498540, by unit type); 0x498546:i16 unit table value + 6 second (shot) group, 0 for none; 0x49854b:i8 unit table byte 11 class; 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4b875e:u16 race table row 25 Mind Blast (value per race); 0x4b876c:u16 race table row 26 Mind Control (value per race); battle building+0x4:i16 building type; battle building+0xc:u8 race byte; battle building+0x10:ptr next battle building; battle unit+0x4:u32 unit type; battle unit+0x8:u8 side at the start; battle unit+0x18:u8 side (player number); battle unit+0x30:ptr next battle unit; 0x4dcec8-0x4dd35c:u32 group wanted flags (293 values, one per sprite group 0 to 292; read back to build the list) |
| Writes | 0x4dcec8-0x4dd35c:u32 group wanted flags (all cleared, then 1 for each wanted group); 0x4dd35c-0x4dd7f0:u32 phase group list (cleared, then the wanted groups in rising order; passed to 0x44cf46) |
| Random | none |
| Calls | 0x45f34c; 0x424132 JuggernautRaceValueOfBattleUnit; 0x4240f3 BerserkRaceValueOfBattleUnit; 0x44cf46 SpriteSetLoadFreeingOldSets; 0x430287 DebugLogMessageWrite |
| Called by | 0x43be42 ToolbarListAndSpriteSetLoadForView |
| Data | buildings.csv; units.csv; races.csv; sprite_groups.json#loading |
| Tests |  |

## What it does

Loads the Combat Phase sprite set for the replayed battle (nothing when there is none): it marks the fixed groups of 0x47f194 and 0x47f1c8, each battle building's picture group plus its race byte, and for each battle unit its battle group (plus the race of its side unless its class is 9 or 10; replaced by 273 + type for a Juggernaut unit or 269 + type for a Berserk one), its shot group when not 0, and for a Command Corps (type 15) groups 278 and 279 when the race of its starting side has Mind Blast and 280 and 281 when it has Mind Control. It then lists the marked groups in rising order and loads them through SpriteSetLoadFreeingOldSets 0x44cf46, writing 'Could not load Combat Phase sprites.' to DEBUG.TXT on failure.

## How it is used

Called only from 0x43be42 with view 3, when the battle view opens for a replay of the Combat Report.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x43bc64-0x43bc6a
ptr wanted = 0x4dcec8     # group wanted flags: u32[293], one per sprite group 0 to 292 ; 0x43bc6b
i32 count = 0     # local [ebp-4]                                ; 0x43bc70-0x43bc72
if u32[0x57e834] replayed_battle_record == 0                     ; 0x43bc75
    go to done     # nothing loaded, no message                  ; 0x43bc7c
end
call 0x45f34c(wanted, 0, 0x494)     # C runtime memset: every flag cleared ; 0x43bc82-0x43bc8f
call 0x45f34c(0x4dd35c, 0, 0x494)     # C runtime memset: the phase group list u32[293] cleared ; 0x43bc92-0x43bca3
i32 index = 0                                                    ; 0x43bca6
while index < 13 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43bca8
    i32 group = u32[0x47f194 + index * 4]     # fixed list: 93 to 100, 16, 12, 101, 102, 103 ; 0x43bca8
    u32[wanted + group * 4] = 1                                  ; 0x43bcaf
    index = index + 1                                            ; 0x43bcb6
end     # loop test                                              ; 0x43bcb7-0x43bcba
index = 0                                                        ; 0x43bcbc
while index < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43bcbe
    group = u32[0x47f1c8 + index * 4]     # fixed list: 134, 135, 136, 137, 139, 140 ; 0x43bcbe
    u32[wanted + group * 4] = 1                                  ; 0x43bcc5
    index = index + 1                                            ; 0x43bccc
end     # loop test                                              ; 0x43bccd-0x43bcd0
ptr building = u32[u32[0x57e834] + 0x60]     # first battle building ; 0x43bcd2-0x43bcd7
while building != 0                                              ; 0x43bcda-0x43bcdc, 0x43bcfe-0x43bd00
    i32 building_group = sx16(i16[0x4979a8 + sx16(i16[building + 4]) * 40])     # building table 16-bit value + 4 picture group of the building type ; 0x43bcde-0x43bce5
    building_group = building_group + zx8(u8[building + 0xc])     # battle building race byte ; 0x43bced-0x43bcf2
    u32[wanted + building_group * 4] = 1                         ; 0x43bcf4
    building = u32[building + 0x10]     # next battle building   ; 0x43bcfb
end
ptr unit = u32[u32[0x57e834] + 0x58]     # first battle unit     ; 0x43bd02-0x43bd07
while unit != 0                                                  ; 0x43bd0a-0x43bd0c, 0x43bdfc-0x43bdfe
    i32 unit_group = sx16(i16[0x498544 + u32[unit + 4] * 24])     # unit table 16-bit value + 4 battle picture group of the unit type ; 0x43bd12-0x43bd18
    i32 unit_class = sx8(i8[0x49854b + u32[unit + 4] * 24])     # unit table byte 11 class ; 0x43bd20-0x43bd26
    if unit_class != 0xa and unit_class != 9                     ; 0x43bd2e-0x43bd36
        unit_group = unit_group + sx8(i8[0x4ed50e + zx8(u8[unit + 0x18]) * 0x25e])     # race of the side (player number) ; 0x43bd38-0x43bd4b
    end
    if JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0     # stdcall ; 0x43bd4d-0x43bd55
        unit_group = u32[unit + 4] + 0x111     # replaces the group above: 273 + type ; 0x43bd57-0x43bd5a
    else                                                         ; 0x43bd60
        if BerserkRaceValueOfBattleUnit 0x4240f3(unit) != 0     # stdcall ; 0x43bd62-0x43bd6a
            unit_group = u32[unit + 4] + 0x10d     # replaces the group above: 269 + type ; 0x43bd6c-0x43bd6f
        end
    end
    u32[wanted + unit_group * 4] = 1                             ; 0x43bd75
    i32 shot_group = sx16(i16[0x498546 + u32[unit + 4] * 24])     # unit table 16-bit value + 6 second (shot) group ; 0x43bd7c-0x43bd82
    if shot_group != 0                                           ; 0x43bd8a-0x43bd8c
        u32[wanted + shot_group * 4] = 1                         ; 0x43bd8e
    end
    if u32[unit + 4] == 0xf     # Command Corps                  ; 0x43bd95-0x43bd99
        i32 start_race = sx8(i8[0x4ed50e + zx8(u8[unit + 8]) * 0x25e])     # race of the side at the start ; 0x43bd9b-0x43bda6
        if u16[0x4b875e + start_race * 2] != 0     # race table row 25 Mind Blast ; 0x43bdae-0x43bdb7
            u32[wanted + 0x45c] = 1     # group 279                ; 0x43bdb9-0x43bdbe
            u32[wanted + 0x458] = 1     # group 278                ; 0x43bdc4
        end
        start_race = sx8(i8[0x4ed50e + zx8(u8[unit + 8]) * 0x25e])     ; 0x43bdca-0x43bdd5
        if u16[0x4b876c + start_race * 2] != 0     # race table row 26 Mind Control ; 0x43bddd-0x43bde6
            u32[wanted + 0x464] = 1     # group 281                ; 0x43bde8-0x43bded
            u32[wanted + 0x460] = 1     # group 280                ; 0x43bdf3
        end
    end
    unit = u32[unit + 0x30]     # next battle unit               ; 0x43bdf9
end
i32 group_number = 0                                             ; 0x43be04
while group_number < 0x125 (signed)     # tested at the end of each pass; the first pass always runs; groups 0 to 292 ; 0x43be06
    if u32[wanted + group_number * 4] != 0                       ; 0x43be06-0x43be0a
        u32[0x4dd35c + count * 4] = group_number     # phase group list, rising order ; 0x43be0c-0x43be0f
        count = count + 1                                        ; 0x43be16
    end
    group_number = group_number + 1                              ; 0x43be19
end     # loop test                                              ; 0x43be1a-0x43be1f
u32 loaded = SpriteSetLoadFreeingOldSets 0x44cf46(0x4dd35c, count)     # stdcall ; 0x43be21-0x43be29
if loaded == 0                                                   ; 0x43be2e-0x43be30
    DebugLogMessageWrite 0x430287(0x47f22f 'Could not load Combat Phase sprites.')     # a DEBUG.TXT line only ; 0x43be32-0x43be37
end
done: frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret     # eax as the last call left it (0 when nothing was loaded); no caller reads it ; 0x43be3c-0x43be41
```
