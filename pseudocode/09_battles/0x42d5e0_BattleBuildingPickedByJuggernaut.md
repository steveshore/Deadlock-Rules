# 0x42d5e0 BattleBuildingPickedByJuggernaut
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42d5e0 |
| Name | BattleBuildingPickedByJuggernaut |
| Range | 0x42d5e0-0x42d619 57 sha256:ca97ac2c8003e33c5aba6d577434f7ebaf55d12d7aa6ad3620b6dbdfad5bb9b4 |
| System | 9 |
| File | 09_battles/0x42d5e0_BattleBuildingPickedByJuggernaut.md |
| Status | written |
| Build order | 1 |
| Tracker | 983 |
| Rules | F20.2 |
| Arguments | stdcall ret 4; building:ptr@[ebp+8] (battle building entry) |
| Returns | i32@eax 1 when a battle unit with Juggernaut applying holds this building as its building target, else 0 |
| Reads | 0x4d10c4:ptr current battle record, + 0x58 (ptr first battle unit); battle unit + 0x2c (ptr building target), + 0x30 (ptr next battle unit) |
| Writes | none |
| Random | none |
| Calls | 0x424132 JuggernautRaceValueOfBattleUnit |
| Called by | 0x42d619 JuggernautBuildingTargetChooseAndHit |
| Data | none |
| Tests | T3-0x42d5e0-01 |

## What it does

Tells whether a battle building is already picked by a Juggernaut (spec F20.2 .235546): it walks the current battle's unit list and gives 1 at the first unit whose building target (+0x2c) is this building and for which Juggernaut applies (0x424132), else 0.

## How it is used

The Juggernaut building choice 0x42d619 skips a building for which this gives 1 (call at 0x42d730).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x42d5e0-0x42d5e4
ptr building = argument 1     # battle building entry         ; 0x42d5e5
ptr unit = u32[u32[0x4d10c4] + 0x58]     # current battle record: first battle unit ; 0x42d5e8-0x42d5ed
while unit != 0     # tested at 0x42d5f0 before the first pass and at 0x42d60d after each ; 0x42d5f0-0x42d5f2, 0x42d60d-0x42d60f
    if u32[unit + 0x2c] == building and JuggernautRaceValueOfBattleUnit 0x424132(unit) != 0     # its building target is this one and Juggernaut applies ; 0x42d5f4-0x42d601
        return 1     # jumps to the frame exit                ; 0x42d603-0x42d608
    end
    unit = u32[unit + 0x30]     # next battle unit            ; 0x42d60a
end
return 0                                                      ; 0x42d611
frame pop esi; pop ebx; pop ebp; ret 4                        ; 0x42d613-0x42d616
```
