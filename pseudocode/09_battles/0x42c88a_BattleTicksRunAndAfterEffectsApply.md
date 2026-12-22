# 0x42c88a BattleTicksRunAndAfterEffectsApply
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42c88a |
| Name | BattleTicksRunAndAfterEffectsApply |
| Range | 0x42c88a-0x42cefa 1648 sha256:6c740341bd7b07d7e1709eaadb6db75a12c0c467205b0012d70041297a0e6353 |
| System | 9 |
| File | 09_battles/0x42c88a_BattleTicksRunAndAfterEffectsApply.md |
| Status | written |
| Build order | 26 |
| Tracker | 975 |
| Rules | F20.3; F20.4; U4; U8 |
| Arguments | none (no arguments; works on the current battle record at 0x4d10c4) |
| Returns | none (eax is left as the last instruction left it; no caller reads it) |
| Reads | 0x4d10c4:ptr current battle record (the address is also loaded as a number); battle record + 0x2 (ptr territory), + 0x6 (i16 defending player), + 0x8 (i16 attacking player), + 0xa (u8 player mask of the colonies in the battle), + 0xb (u8 settlement field flag), + 0x58 (ptr first battle unit), + 0x60 (ptr first battle building); battle unit + 0x0 (ptr map unit record; for a fortification its building record), + 0x4 (u32 unit type), + 0x8 (u8 side at the start), + 0x9 (u8 battle order: 1 Berserk), + 0x10 (i16 damage when it joined), + 0x12 (i16 retreat damage), + 0x17 (u8 alive), + 0x18 (u8 side now: player number), + 0x19 (i8 column, 127 after leaving the field), + 0x1a (i8 row, 127 after leaving the field), + 0x1e (i16 damage), + 0x30 (ptr next battle unit); battle building entry + 0x0 (ptr building record), + 0x4 (i16 building type), + 0x8 (i16 battle damage), + 0xe (i16 battle hit points), + 0x10 (ptr next entry); map unit + 0xb (name text, compared), + 0x40 (ptr came-from territory); building record + 0x4 (i8 building type), + 0x14 (u16 labor left); territory + 0x1a (i16 territory number), + 0x20 (i8 owner), + 0x21 (i8 terrain), + 0x30 (i16 colonists), + 0x76 (address of the defender list head), + 0x7a (address of the invader list head); 0x478f44:u32 watched battle replay flag (not 0: return after the ticks); 0x47fb48:u32 player count (compared unsigned with the defending player, signed with the loop counter); 0x4bfdb8:u32 battle record count; 0x4bfdcc:u32 attackers alive; 0x4bfdd0:u32 defenders alive; 0x4ed50c:address player records of 0x25e bytes (the address is used as a number); 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c); 0x4a1068:ptr race name strings (one 32-bit pointer per race); 0x498554:i8 unit table byte 20 defense (24-byte records from 0x498540); 0x4979ab:i8 building table byte 7 family (40-byte records from 0x4979a4; 13 Housing); 0x4979ca:i8 building table byte 38 hit points (40-byte records from 0x4979a4, read signed); 0x4792e7:address special unit name string (bytes 04 00 then 'trawn Respawn'; passed to lstrcmpA); local price records at ebp-0x48 and ebp-0x7c filled by PriceOfBuildingType 0x4295cd (+ 0 full labor, i32) |
| Writes | 0x4bfdb8:u32 battle record count (- 1 when the battle is skipped; set to 0 when it is 32 or more at the end); battle unit + 0x17 (u8 alive = 0 for types 16 to 18, warheads); territory + 0x30 (u16 colonists: max(0, colonists - 100) per killed Militia while defenders are left; + 100 per living Militia with no defenders left, which cannot happen; 0 after a battle on the settlement field (flag + 0xb) with no defenders left when the defending player still owns the territory); building record + 0x14 (u16 labor left, 16-bit add, wraps: + damage x full labor / battle defense for a fortification unit, + min(damage, battle hit points) x full labor / table hit points for a battle building); map unit + 0x2c (u16 damage = min(table defense - 1, battle damage) for a survivor), + 0x8 (u8 owner = the new side for a survivor that changed sides), + 0xa (u8 move points left = 127), + 0x44 (u32 destination = 0) and + 0x6 (u8 unit type + 3) on the special-name path; through the callees: the tick routines 0x42fa99 and 0x42f9eb write the whole battle state (units, field, 0x4bfdc0 tick, 0x4bfdcc, 0x4bfdd0, 0x4d1864 battle random seed); UnitExperienceGain 0x451067 writes map unit + 0x28 and + 0x2a; UnitListMoveUnit 0x422318, UnitMoveToTerritory 0x422886 and UnitRemoveWithCargo 0x4227fb write the territory unit lists; 0x437118 and 0x437021 write the message log |
| Random | none |
| Calls | 0x42b7cd BattleIsSkipped; 0x42fa99 BattleTickMoveAndFirePhases; 0x42f9eb BattleEndCheckWithTickLimit; 0x42b768 BattleIsMissileOnly; 0x437118 EventMessagePostWithLogValues; 0x437021 EventMessagePost; 0x4295cd PriceOfBuildingType; 0x423d6c DefenseOfBattleUnit; 0x451067 UnitExperienceGain; 0x422318 UnitListMoveUnit; 0x4658b1; 0x422886 UnitMoveToTerritory; 0x4227fb UnitRemoveWithCargo |
| Called by | 0x42ef7e BorderBattleOfCrossingArmiesFight; 0x42f142 InvaderColoniesPairBattleFight; 0x42f3cd TerritoryMainBattleSetUpAndRun |
| Data | units.csv; buildings.csv; races.csv; events.json |
| Tests | T3-0x42c88a-01 |

## What it does

Fights the current battle and applies its results (spec F20.3 .240486, F20.4). When BattleIsSkipped 0x42b7cd gives 1 it only takes 1 off the battle record count 0x4bfdb8 and returns. Otherwise it calls the end test 0x42f9eb and, while that gives 0, the tick 0x42fa99; in a watched replay (0x478f44 not 0) it returns there. Then, in this order: (1) messages: missile-only battle (0x42b768) 38 to the defender when it is a colony and 39 to the attacker, else with no attackers alive 32 to the defender and 34 to the attacker, else 33 and 31; 39 to every other colony in the player mask. (2) every battle unit in list order: Militia (type 22): when it is dead and defenders are left, territory colonists = max(0, colonists - 100) (32-bit signed compare, low 16 bits stored); fortification unit (types 19 to 21) with 16-bit signed damage above 0 and below its retreat damage: building labor left += lower 32 bits of (damage x full labor), sign-extended and divided by DefenseOfBattleUnit (signed, rounds toward zero), low 16 bits added, wraps; warheads (16 to 18) are set dead; any other unit, and the warheads, survive when alive and not on battle order 1 (Berserk), or when column and row are both 127 (left the field): the map unit's damage becomes min(unit table defense - 1, battle damage) (signed 16-bit), UnitExperienceGain is called when the defending player is below the player count (unsigned) unless the unit left the field with the damage it joined with, and a unit whose side changed gets the new owner, is counted for the defender or the attacker, and in a battle on the settlement field (a normal battle on land) moves between the territory's defender and invader lists; every other unit is removed with its cargo (0x4227fb), except a type 1 or 5 unit with the special name 0x4792e7 whose came-from territory belongs to its side, which is moved there and becomes type + 3 (removed only if the move is refused). (3) a battle on the settlement field with no defenders alive in a territory the defending player still owns sets colonists to 0. (4) messages 40 and 41 for the units taken by the defender, then for those taken by the attacker; the words 'unit'/'units' and 'unit is'/'units are' of both pairs come from the defender's count. (5) every battle building in list order with 16-bit signed damage above 0 that is below its battle hit points, or of family 13 Housing: when the table hit points (signed byte) are above 0, labor left += lower 32 bits of (min(damage, battle hit points) x full labor), sign-extended and divided by the table hit points (signed, rounds toward zero), low 16 bits added, wraps. (6) a battle record count of 32 or more becomes 0.

## How it is used

Called once per battle, right after the record is opened and the units are placed, by the border battle 0x42ef7e, the battle between two invading colonies 0x42f142 and the territory battle 0x42f3cd. Draw order: the routine itself calls no draw routine. (a) The ticks come first: each 0x42fa99 runs the move phase (BattleUnitMoveStep 0x42e5ab per unit in acting order; it steps no battle seed, as the tie-break of its target choice 0x42da92 can never run, and makes first-generator draws only in a watched replay) and then the fire phase (BattleUnitFireStep 0x42eaec per unit; its steps of the battle seed 0x4d1864 and its replay-only first-generator draws are listed in that routine); the end test BattleEndCheckWithTickLimit 0x42f9eb and its 0x42e3da draw nothing. (b) After the ticks, not in a replay: the message routines 0x437118 and 0x437021 draw nothing themselves, but on the host each message to a computer colony runs that colony's reaction routine through the table at 0x470b24 (0x437021 with the two extra values 0), and the reactions 0x4153dd and 0x415138 can draw the first generator for messages 31 to 34 and 38 (spec .65759, F33 .376705, .377888); then, per battle unit in list order, the only draw of the battle's own code is UnitExperienceGain 0x451067 for each survivor that qualifies: one second-generator draw, RandomBelowLimit(70), made only while the unit's experience is below 500 (it may then post message 2 or 3 through 0x437021; on the host a computer colony's reaction to message 3, 0x415138, can draw the first generator, spec .377888). PriceOfBuildingType, DefenseOfBattleUnit, UnitListMoveUnit, UnitMoveToTerritory and UnitRemoveWithCargo have Random cells of none (their own calls only). The battle seed is not stepped after the ticks.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x7c; push ebx; push esi; push edi ; 0x42c88a-0x42c892
# esi holds the address 0x4d10c4 for the whole routine; the code reads the current battle record pointer from it again before every use (written below as battle)
ptr battle_pointer_address = 0x4d10c4     # 0x4d10c4 current battle record pointer ; 0x42c893
if BattleIsSkipped 0x42b7cd() != 0     # a side has no units (F20.4 .257623): no ticks, no messages, no after-effects ; 0x42c898-0x42c89f
    u32[0x4bfdb8] = u32[0x4bfdb8] - 1     # battle record count: the record just opened is given back ; 0x42c8a1
    return     # jumps to the frame exit                         ; 0x42c8a7
end
# the ticks: the end test 0x42f9eb runs first, then one tick 0x42fa99 per pass until the end test gives not 0; the tick's own result is not read
while BattleEndCheckWithTickLimit 0x42f9eb() == 0     # battle end test (tick 750 reached, or 20 ticks after the battle is decided) ; 0x42c8b1-0x42c8b8
    BattleTickMoveAndFirePhases 0x42fa99()     # one battle tick: move phase, then fire phase ; 0x42c8ac
end
if u32[0x478f44] != 0, return     # watched battle replay flag: a replay changes nothing after its ticks; jumps to the frame exit ; 0x42c8ba-0x42c8c1
ptr battle = u32[0x4d10c4]     # current battle record: + 0x2 territory, + 0x6 defending player (i16), + 0x8 attacking player (i16), + 0xa player mask, + 0xb settlement field flag, + 0x58 first battle unit, + 0x60 first battle building ; 0x42c8c7
ptr territory = u32[battle + 0x2]     # territory record of the battle (edi) ; 0x42c8c9

# messages to the two sides (F20.4 .258868). 0x437118(player, message, four message arguments, two extra values kept with the message)
if BattleIsMissileOnly 0x42b768() != 0     # every unit a warhead, or the defending side had no unit ; 0x42c8cc-0x42c8d3
    if sx16(i16[battle + 0x6]) < u32[0x47fb48] (unsigned)     # the defending player is a colony: below the player count (a negative number fails, unsigned) ; 0x42c8d5-0x42c8e1
        EventMessagePostWithLogValues 0x437118(sx16(i16[battle + 0x6]), 0x26, u32[0x4a1068 + sx8(i8[0x4ed50e + sx16(i16[battle + 0x8]) * 0x25e]) * 4], territory, 0, 0, sx16(i16[battle + 0x8]), sx16(i16[territory + 0x1a]))     # message 38 to the defender: race name of the attacker's race (player record + 2), territory; extras: attacking player, territory number ; 0x42c8e3-0x42c91d
    end
    EventMessagePost 0x437021(sx16(i16[battle + 0x8]), 0x27, territory, 0, 0, 0)     # message 39 to the attacker ; 0x42c922-0x42c937
else
    if u32[0x4bfdcc] == 0     # attackers alive: none left, the defenses hold ; 0x42c93c-0x42c943
        EventMessagePostWithLogValues 0x437118(sx16(i16[battle + 0x6]), 0x20, territory, u32[0x4a1068 + sx8(i8[0x4ed50e + sx16(i16[battle + 0x8]) * 0x25e]) * 4], 0, 0, sx16(i16[battle + 0x8]), sx16(i16[territory + 0x1a]))     # message 32 to the defender: territory, race name of the attacker; extras: attacking player, territory number ; 0x42c949-0x42c983
        EventMessagePostWithLogValues 0x437118(sx16(i16[battle + 0x8]), 0x22, u32[0x4a1068 + sx8(i8[0x4ed50e + sx16(i16[battle + 0x6]) * 0x25e]) * 4], territory, 0, 0, sx16(i16[battle + 0x6]), sx16(i16[territory + 0x1a]))     # message 34 to the attacker: race name of the defender, territory; extras: defending player, territory number ; 0x42c988-0x42c9c7
    else
        EventMessagePostWithLogValues 0x437118(sx16(i16[battle + 0x6]), 0x21, u32[0x4a1068 + sx8(i8[0x4ed50e + sx16(i16[battle + 0x8]) * 0x25e]) * 4], territory, 0, 0, sx16(i16[battle + 0x8]), sx16(i16[territory + 0x1a]))     # message 33 to the defender: race name of the attacker, territory; extras: attacking player, territory number ; 0x42c9c9-0x42ca03
        EventMessagePostWithLogValues 0x437118(sx16(i16[battle + 0x8]), 0x1f, u32[0x4a1068 + sx8(i8[0x4ed50e + sx16(i16[battle + 0x6]) * 0x25e]) * 4], territory, 0, 0, sx16(i16[battle + 0x6]), sx16(i16[territory + 0x1a]))     # message 31 to the attacker: race name of the defender, territory; extras: defending player, territory number ; 0x42ca08-0x42ca42
    end
end
# message 39 to every other colony in the battle's player mask
i32 player = 0                                                   ; 0x42ca47-0x42ca49
while player < i32[0x47fb48] (signed)     # player count; tested before the first pass and after each ; 0x42ca82-0x42ca88
    if ((1 << player) & zx8(u8[battle + 0xa])) != 0 and player != sx16(i16[battle + 0x6]) and player != sx16(i16[battle + 0x8])     # in the mask, and neither the defender nor the attacker ; 0x42ca4b-0x42ca70
        EventMessagePost 0x437021(player, 0x27, territory, 0, 0, 0)     # message 39 ; 0x42ca72-0x42ca7c
    end
    player = player + 1                                          ; 0x42ca81
end

# the units, in battle list order (F20.4 .259385)
i32 taken_by_defender = 0     # local_0x4: survivors that changed to the defending side ; 0x42ca8a-0x42ca8c
i32 taken_by_attacker = 0     # local_0x8: survivors that changed to any other side ; 0x42ca8f-0x42ca91
ptr unit = u32[battle + 0x58]     # first battle unit (ebx); + 0x0 map unit record (a fortification: its building record), + 0x4 unit type, + 0x8 side at the start, + 0x9 battle order, + 0x10 damage when it joined, + 0x12 retreat damage, + 0x17 alive, + 0x18 side now, + 0x19 column, + 0x1a row, + 0x1e damage, + 0x30 next ; 0x42ca94-0x42ca96
while unit != 0     # tested before the first pass at 0x42ca99 and after each at 0x42cd1f ; 0x42ca99-0x42ca9b, 0x42cd1f-0x42cd21
    # the type tests are made on type - 16 with two subtractions of 3: below 3 (types 16 to 18), below 6 (19 to 21), equal to 6 (22); a type below 16 wraps to a large unsigned number and is "any other"
    u32 unit_type = u32[unit + 0x4]                              ; 0x42caa1
    if unit_type == 22     # Militia: (type - 16 - 3 - 3) == 0 ; 0x42caa4-0x42caa7, 0x42cab0, 0x42cab5
        if u32[0x4bfdd0] == 0     # defenders alive: none left ; 0x42cabb-0x42cac2
            if u8[unit + 0x17] != 0     # a living Militia with no defenders left: this cannot happen (spec .259385) ; 0x42cac4-0x42cac8
                u16[u32[battle + 0x2] + 0x30] = trunc16(u16[u32[battle + 0x2] + 0x30] + 100)     # territory colonists + 100, 16-bit, wraps ; 0x42cace-0x42cad8
            end
        else
            if u8[unit + 0x17] == 0     # a Militia that was killed, with defenders left ; 0x42cadd-0x42cae1
                i32 reduced = sx16(i16[u32[battle + 0x2] + 0x30]) - 100     # local_0xc: territory colonists - 100, 32-bit ; 0x42cae7-0x42caf3
                i32 zero = 0     # local_0x10                        ; 0x42caf6-0x42caf8
                u16[u32[battle + 0x2] + 0x30] = trunc16(max(zero, reduced))     # signed 32-bit compare (reduced when 0 <= reduced, else 0); the low 16 bits are stored, so the colonists never go below 0 ; 0x42cafb-0x42cb17
            end
        end
    else if unit_type >= 19 and unit_type <= 21     # fortification unit (F20.3 .240486): its damage becomes labor left on its building; the borrow test of the second subtraction ; 0x42cab3
        ptr building = u32[unit + 0x0]     # the fortification's building record (edi; the territory pointer in edi is not used again) ; 0x42cb1c
        if sx16(i16[unit + 0x1e]) > 0 and i16[unit + 0x1e] < i16[unit + 0x12] (signed 16-bit)     # damaged, and damage below the retreat damage (the unit was not destroyed) ; 0x42cb1e-0x42cb31
            # price: 13 32-bit numbers at local_0x48; + 0 is the full labor of the building type
            PriceOfBuildingType 0x4295cd(0x4ed50c + zx8(u8[unit + 0x8]) * 0x25e, sx8(i8[building + 0x4]), sx8(i8[u32[battle + 0x2] + 0x21]), address of local_0x48)     # player record of the unit's side at the start, building type, territory terrain ; 0x42cb37-0x42cb5c
            if DefenseOfBattleUnit 0x423d6c(unit) > 0 (signed)     # always true: the result is at least 1 ; 0x42cb61-0x42cb69
                i32 defense = DefenseOfBattleUnit 0x423d6c(unit)     # called a second time; pushed, then popped into edx at 0x42cb7d ; 0x42cb6f-0x42cb75, 0x42cb7d-0x42cb7e
                i32 labor_product = lower32(sx16(i16[unit + 0x1e]) * i32[local_0x48])     # damage x full labor, signed; the upper 32 bits are dropped (the pop overwrites edx) ; 0x42cb76-0x42cb7a
                u16[building + 0x14] = trunc16(u16[building + 0x14] + trunc16(labor_product / defense))     # labor left += quotient; signed division of the sign-extended lower 32 bits, rounds toward zero, the quotient is kept; 16-bit add, wraps ; 0x42cb80-0x42cb87
            end
        end
    else
        if unit_type >= 16 and unit_type <= 18, u8[unit + 0x17] = 0     # warhead (the borrow test of the first subtraction): never alive after a battle (U4) ; 0x42caaa, 0x42cb8c
        if (u8[unit + 0x17] != 0 and u8[unit + 0x9] != 1) or (sx8(i8[unit + 0x19]) == 0x7f and sx8(i8[unit + 0x1a]) == 0x7f)     # alive and not on the Berserk order (battle order 1); or column and row 127: the unit left the field (0x42e3da) and its move was not refused. The cell is tested only when the first pair fails ; 0x42cb90-0x42cbb0
            # survivor: the map unit keeps its damage, capped at the unit table defense - 1
            i16 damage_limit = trunc16(sx8(i8[0x498554 + u32[unit + 0x4] * 24]) - 1)     # local_0x12: unit table byte 20 defense (24-byte records from 0x498540) - 1 ; 0x42cbb6-0x42cbc5
            u16[u32[unit + 0x0] + 0x2c] = min(damage_limit, i16[unit + 0x1e])     # map unit damage; signed 16-bit compare (damage_limit when damage_limit < damage, else damage) ; 0x42cbc9-0x42cbe0
            # experience: not for a unit that left the field with the damage it joined with
            if i16[unit + 0x1e] != i16[unit + 0x10] or sx8(i8[unit + 0x19]) != 0x7f or sx8(i8[unit + 0x1a]) != 0x7f     # damaged in this battle, or still on the field ; 0x42cbe4-0x42cbfe
                if sx16(i16[battle + 0x6]) < u32[0x47fb48] (unsigned)     # the defending player is a colony ; 0x42cc00-0x42cc0c
                    UnitExperienceGain 0x451067(u32[unit + 0x0])     # 30 + RandomBelowLimit(70) while experience is below 500: one second-generator draw ; 0x42cc0e-0x42cc10
                end
            end
            if u8[unit + 0x18] != u8[unit + 0x8]     # the side now is not the side at the start: mind controlled (F20.4 .260175) ; 0x42cc15-0x42cc1b
                if zx8(u8[unit + 0x18]) == sx16(i16[battle + 0x6])     # now on the defending side; cmp, sete, and 1, test ; 0x42cc21-0x42cc36
                    taken_by_defender = taken_by_defender + 1          ; 0x42cc38-0x42cc3b
                else
                    taken_by_attacker = taken_by_attacker + 1          ; 0x42cc3d
                end
                u8[u32[unit + 0x0] + 0x8] = u8[unit + 0x18]     # map unit owner = the new side ; 0x42cc40-0x42cc45
                if u8[battle + 0xb] != 0     # settlement field flag (a normal battle on land): the unit changes list in the battle territory ; 0x42cc48-0x42cc4e
                    if zx8(u8[unit + 0x18]) == sx16(i16[battle + 0x8])     # now on the attacking side; cmp, sete, and 1, test ; 0x42cc54-0x42cc69
                        UnitListMoveUnit 0x422318(u32[unit + 0x0], u32[battle + 0x2], u32[battle + 0x2] + 0x76, u32[battle + 0x2] + 0x7a)     # from the territory's defenders (+ 0x76) to its invaders (+ 0x7a) ; 0x42cc6b-0x42cc89
                    else
                        UnitListMoveUnit 0x422318(u32[unit + 0x0], u32[battle + 0x2], u32[battle + 0x2] + 0x7a, u32[battle + 0x2] + 0x76)     # from the invaders to the defenders ; 0x42cc8e-0x42ccac
                    end
                end
            end
        else
            # destroyed: dead on the field, on the Berserk order and still on the field, or its leaving move was refused (column 126)
            ptr dead_unit = unit     # edi                              ; 0x42ccae
            if (u32[dead_unit + 0x4] == 1 or u32[dead_unit + 0x4] == 5) and lstrcmpA 0x4658b1(u32[dead_unit + 0x0] + 0xb, 0x4792e7) == 0 and sx8(i8[u32[u32[dead_unit + 0x0] + 0x40] + 0x20]) == zx8(u8[dead_unit + 0x18])     # type 1 or 5, the map unit's name equals the string at 0x4792e7 (bytes 04 00), and the owner of its came-from territory (map unit + 0x40) is its side now (F20.4 .260836); tests in this order, each stops at the first that fails ; 0x42ccb0-0x42cce0
                u8[u32[dead_unit + 0x0] + 0xa] = 0x7f     # map unit move points left = 127 ; 0x42cce2-0x42cce4
                u32[u32[dead_unit + 0x0] + 0x44] = 0     # map unit destination cleared ; 0x42cce8-0x42ccec
                if UnitMoveToTerritory 0x422886(u32[dead_unit + 0x0], u32[u32[dead_unit + 0x0] + 0x40], 0) == 0     # move to the came-from territory ; 0x42ccef-0x42ccff
                    u8 remove = 1     # al: the move was refused     ; 0x42cd01-0x42cd03
                else
                    u8[u32[dead_unit + 0x0] + 0x6] = trunc8(u8[u32[dead_unit + 0x0] + 0x6] + 3)     # map unit type + 3 (1 becomes 4, 5 becomes 8) ; 0x42cd05-0x42cd07
                    remove = 0                                       ; 0x42cd0b-0x42cd0d
                end
            else
                remove = 1     # not the special name            ; 0x42cd0f
            end
            if remove != 0, UnitRemoveWithCargo 0x4227fb(u32[unit + 0x0])     # the map unit is removed, with its cargo ; 0x42cd11-0x42cd17
        end
    end
    unit = u32[unit + 0x30]     # next battle unit               ; 0x42cd1c
end

# a battle on the settlement field (a normal battle on land) with no defenders left, in a territory the defending player still owns: colonists = 0 (F20.4 .260665)
if u32[0x4bfdd0] == 0 and u8[battle + 0xb] != 0 and sx8(i8[u32[battle + 0x2] + 0x20]) == sx16(i16[battle + 0x6])     # defenders alive 0; settlement field flag; territory owner is the defending player ; 0x42cd27-0x42cd49
    u16[u32[battle + 0x2] + 0x30] = 0     # territory colonists   ; 0x42cd4b-0x42cd50
end

# mind control messages (F20.4 .260175). 0x479311 'unit', 0x479316 'units', 0x47931c 'unit is', 0x479324 'units are'
if taken_by_defender != 0                                        ; 0x42cd56-0x42cd5a
    EventMessagePost 0x437021(sx16(i16[battle + 0x6]), 0x28, taken_by_defender, (taken_by_defender == 1 ? 0x479311 : 0x479316), 0, 0)     # message 40 to the defender: count, 'unit' or 'units' ; 0x42cd5c-0x42cd7f
    EventMessagePost 0x437021(sx16(i16[battle + 0x8]), 0x29, u32[0x4a1068 + sx8(i8[0x4ed50e + sx16(i16[battle + 0x6]) * 0x25e]) * 4], taken_by_defender, (taken_by_defender == 1 ? 0x47931c : 0x479324), 0)     # message 41 to the attacker: race name of the defender, count, 'unit is' or 'units are' ; 0x42cd84-0x42cdc0
end
if taken_by_attacker != 0                                        ; 0x42cdc5-0x42cdc9
    # both 16-bit values are chosen from taken_by_defender (local_0x4), not from the count that is shown
    EventMessagePost 0x437021(sx16(i16[battle + 0x8]), 0x28, taken_by_attacker, (taken_by_defender == 1 ? 0x479311 : 0x479316), 0, 0)     # message 40 to the attacker ; 0x42cdcb-0x42cdee
    EventMessagePost 0x437021(sx16(i16[battle + 0x6]), 0x29, u32[0x4a1068 + sx8(i8[0x4ed50e + sx16(i16[battle + 0x8]) * 0x25e]) * 4], taken_by_attacker, (taken_by_defender == 1 ? 0x47931c : 0x479324), 0)     # message 41 to the defender: race name of the attacker ; 0x42cdf3-0x42ce2f
end

# the buildings, in battle building list order (F20.3 .240486): damage becomes labor left
ptr entry = u32[battle + 0x60]     # first battle building (ebx): + 0x0 building record, + 0x4 building type (i16), + 0x8 battle damage (i16), + 0xe battle hit points (i16), + 0x10 next ; 0x42ce34-0x42ce36
while entry != 0     # tested before the first pass at 0x42ce39 and after each at 0x42cedb ; 0x42ce39-0x42ce3b, 0x42cedb-0x42cedd
    if i16[entry + 0x8] > 0 (signed 16-bit) and (i16[entry + 0x8] < i16[entry + 0xe] (signed 16-bit) or sx8(i8[0x4979ab + sx16(i16[entry + 0x4]) * 40]) == 13)     # damaged, and not destroyed or of family 13 Housing (building table byte 7, 40-byte records from 0x4979a4), which stays when destroyed ; 0x42ce41-0x42ce68
        # price: 13 32-bit numbers at local_0x7c; + 0 is the full labor of the building type
        PriceOfBuildingType 0x4295cd(0x4ed50c + sx16(i16[battle + 0x6]) * 0x25e, sx16(i16[entry + 0x4]), sx8(i8[u32[battle + 0x2] + 0x21]), address of local_0x7c)     # player record of the defending player, building type, territory terrain ; 0x42ce6a-0x42ce90
        if i8[0x4979ca + sx16(i16[entry + 0x4]) * 40] > 0 (signed 8-bit)     # building table byte 38 hit points ; 0x42ce95-0x42cea4
            i32 counted_damage = sx16(min(i16[entry + 0x8], i16[entry + 0xe]))     # signed 16-bit compare (damage when damage < battle hit points, else battle hit points) ; 0x42cea6-0x42ceb8
            i32 building_product = lower32(counted_damage * i32[local_0x7c])     # x full labor, signed; the upper 32 bits are dropped (edx is overwritten) ; 0x42cebb
            u16[u32[entry + 0x0] + 0x14] = trunc16(u16[u32[entry + 0x0] + 0x14] + trunc16(building_product / sx8(i8[0x4979ca + sx16(i16[entry + 0x4]) * 40])))     # building labor left += quotient; signed division of the sign-extended lower 32 bits by the table hit points, rounds toward zero, the quotient is kept; 16-bit add, wraps ; 0x42cebe-0x42ced4
        end
    end
    entry = u32[entry + 0x10]     # next battle building         ; 0x42ced8
end
if u32[0x4bfdb8] >= 0x20 (unsigned), u32[0x4bfdb8] = 0     # battle record count: after the 32nd record the next battle takes record 0 again ; 0x42cee3-0x42ceee
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     # no arguments; eax is left as the last instruction left it ; 0x42cef3-0x42cef9
```
