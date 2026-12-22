# 0x42f5ee TerritoryBorderBattlesThenMainBattle
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f5ee |
| Name | TerritoryBorderBattlesThenMainBattle |
| Range | 0x42f5ee-0x42f6c7 217 sha256:2fc72bd5e324347cfbc09d317ba0262193ce1709e07739427717d2838ab80cb5 |
| System | 9 |
| File | 09_battles/0x42f5ee_TerritoryBorderBattlesThenMainBattle.md |
| Status | written |
| Build order | 29 |
| Tracker | 1008 |
| Rules | F23.3; F20.5; C1 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record whose invaders list is not empty) |
| Returns | none |
| Reads | territory + 0x7a (ptr first invader); came-from territory + 0x7a (ptr first invader); unit + 0x0 (u16 unit number), + 0x6 (i8 unit type), + 0x8 (u8 owner), + 0x40 (ptr territory the unit came from, 0 for none); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 9 warhead) |
| Writes | none (the battles it calls write the units and territories) |
| Random | none |
| Calls | 0x42ef3b UnitListNextByUnitNumber; 0x422ff1 UnitIsOnCovertMission; 0x42ef7e BorderBattleOfCrossingArmiesFight; 0x42f24a InvadingColoniesKnockoutBattlesInRandomOrder; 0x42f3cd TerritoryMainBattleSetUpAndRun |
| Called by | 0x42fbd6 EndOfTurnBattlesStep |
| Data | units.csv |
| Tests | T3-0x42f5ee-01 |

## What it does

Fights every battle of one territory (spec C1 .170326, F20.5 .286617, .620249): it scans the territory's invaders in unit-number order for a unit, not covert (0x422ff1) and not a warhead (class 9), that came from another territory where an invader of another owner, not covert and not a warhead, came from this one; for the first such pair it fights the border battle 0x42ef7e(territory, that neighbor) and starts the scan again; when 0x42ef7e finds no colony for a side (an ocean territory whose units that came one way are all land units), or when the first of this territory's units that came from the neighbor is covert (0x42ef7e names its owner the attacking side with no covert test, 0x42bcbc refuses the unit) and no other unit of that colony crossed either way, so that the battle has no attacker and is skipped (0x42b7cd, 0x42c8a1), nothing changes and the same pair is found again without end. With no pair left it runs 0x42f24a (several invading colonies fight each other first) and then 0x42f3cd (the territory's normal battle).

## How it is used

Draw order: it draws nothing itself; in order come the draws of each border battle 0x42ef7e, then those of 0x42f24a (it sets the battle random seed from the colony order seed 0x4bfdbc and steps it to order the colonies, then fights its battles), then those of 0x42f3cd; each battle loads its record's seed (BattleRecordOpenAndPrepareField 0x42ee56), steps the battle seed in its ticks (BattleTickMoveAndFirePhases 0x42fa99) and makes the second-generator draws of UnitExperienceGain 0x451067 in its results; the replay-only first-generator effects do not run here, as EndOfTurnBattlesStep 0x42fbd6 sets the watched battle replay flag 0x478f44 to 0. The order inside each callee is in its own file.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi   ; 0x42f5ee-0x42f5f3
# argument 1 territory: territory record, whose invaders list (+0x7a) is scanned in unit-number order
scan_again: ptr invader = UnitListNextByUnitNumber 0x42ef3b(u32[argument 1 + 0x7a], -1)     # the invader with the lowest unit number ; 0x42f5f4-0x42f601
while invader != 0                                                 ; 0x42f603-0x42f605, 0x42f6a8-0x42f6aa
    ptr neighbor = u32[invader + 0x40]     # territory the unit came from ; 0x42f60b
    if neighbor != 0 and neighbor != argument 1 and call 0x422ff1(invader) == 0 and sx8(i8[0x49854b + sx8(i8[invader + 0x6]) * 24]) != 9     # came from another territory, not on a covert mission (0x422ff1), its type not of class 9 (warhead) ; 0x42f60e-0x42f637
        ptr other = UnitListNextByUnitNumber 0x42ef3b(u32[neighbor + 0x7a], -1)     # the neighbor's invaders in unit-number order ; 0x42f639-0x42f643
        while other != 0                                           ; 0x42f645-0x42f647, 0x42f693-0x42f695
            if u8[invader + 0x8] != u8[other + 0x8] and call 0x422ff1(other) == 0 and sx8(i8[0x49854b + sx8(i8[other + 0x6]) * 24]) != 9 and u32[other + 0x40] == argument 1     # another owner, not covert, not a warhead, came from this territory ; 0x42f649-0x42f675
                BorderBattleOfCrossingArmiesFight 0x42ef7e(argument 1, neighbor)     # the border battle between the two armies that crossed, fought in this territory; it may fight nothing (no colony for a side at sea, or a covert first unit naming the attacking side with no other unit of its colony crossing), and then the scan finds this pair again without end ; 0x42f677-0x42f67b
                go to scan_again                                   ; 0x42f680
            end
            other = UnitListNextByUnitNumber 0x42ef3b(u32[neighbor + 0x7a], zx16(u16[other + 0x0]))     # next by unit number ; 0x42f685-0x42f691
        end
    end
    invader = UnitListNextByUnitNumber 0x42ef3b(u32[argument 1 + 0x7a], zx16(u16[invader + 0x0]))     # next by unit number ; 0x42f697-0x42f6a6
end
InvadingColoniesKnockoutBattlesInRandomOrder 0x42f24a(argument 1)     # several invading colonies fight each other first ; 0x42f6b0-0x42f6b3
TerritoryMainBattleSetUpAndRun 0x42f3cd(argument 1)     # then the territory's normal battle ; 0x42f6b8-0x42f6bb
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                    ; 0x42f6c0-0x42f6c4
```
