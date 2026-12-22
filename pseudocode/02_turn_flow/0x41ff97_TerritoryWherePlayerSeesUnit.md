# 0x41ff97 TerritoryWherePlayerSeesUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41ff97 |
| Name | TerritoryWherePlayerSeesUnit |
| Range | 0x41ff97-0x41ffd9 66 sha256:7f9e4e2da2c0cea2b9a128df18d1533f1abc6a46d5abf62dd73b4a7531190b86 |
| System | 2 |
| File | 02_turn_flow/0x41ff97_TerritoryWherePlayerSeesUnit.md |
| Status | written |
| Build order | 1 |
| Tracker | 713 |
| Rules | F23.6 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (unit record); viewer:i32@[ebp+0xc] (player number of the viewer) |
| Returns | ptr@eax the territory record where the viewer sees the unit: the unit's current territory (+0x3c) when the viewer owns it; else its start-of-turn territory (+0x38) when the viewer's seen level there is 2 or more and the unit is not on a covert mission; else 0 (also 0 for an empty record, unit type 0) |
| Reads | unit + 0x6 (u8 unit type, 0 = empty record), + 0x8 (i8 owner), + 0x38 (ptr territory where the unit started the turn), + 0x3c (ptr current territory); territory + 0x66 + viewer (i8 seen level 0 to 4) |
| Writes | none |
| Random | none |
| Calls | 0x422ff1 UnitIsOnCovertMission |
| Called by | 0x41e9c2 ComputerTaskForceOwnSeasEnemyTransportTargetPick; 0x41ffd9 ComputerPlayerSeenUnitStrengthsCount |
| Data | none |
| Tests | T3-0x41ff97-01 |

## What it does

Gives the territory where a player sees a unit (spec F23.6): its own units where they are now; another colony's unit where it started the turn, only if the player sees that territory at level 2 or more and the unit is not on a covert mission (missions 1 to 6, UnitIsOnCovertMission 0x422ff1); else 0.

## How it is used

The computer players' continent summary places each unit with it (0x41ffd9, over all 560 unit records, viewer = the computer player), so computer players see units only as a human would; also used by 0x41e9c2 to find enemy units on the ocean.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x41ff97-0x41ff9b
i32 viewer = argument 2     # player number                     ; 0x41ff9c
ptr unit = argument 1     # unit record                         ; 0x41ff9f
if u8[unit + 0x6] == 0, go to not_seen     # unit type 0: an empty record ; 0x41ffa2-0x41ffa6
if viewer == sx8(i8[unit + 0x8])     # the viewer owns the unit ; 0x41ffa8-0x41ffae
    return u32[unit + 0x3c]     # its current territory; jumps to the frame exit ; 0x41ffb0-0x41ffb3
end
ptr start_territory = u32[unit + 0x38]     # territory where the unit started the turn ; 0x41ffb5
if sx8(i8[start_territory + 0x66 + viewer]) < 2 (signed), go to not_seen     # viewer's seen level there ; 0x41ffb8-0x41ffc0
if UnitIsOnCovertMission 0x422ff1(unit) != 0, go to not_seen     ; 0x41ffc2-0x41ffca
return u32[unit + 0x38]     # the start-of-turn territory; jumps to the frame exit ; 0x41ffcc-0x41ffcf
not_seen: return 0                                              ; 0x41ffd1
frame pop esi; pop ebx; pop ebp; ret 8                          ; 0x41ffd3-0x41ffd6
```
