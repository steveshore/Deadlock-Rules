# 0x42ef3b UnitListNextByUnitNumber
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42ef3b |
| Name | UnitListNextByUnitNumber |
| Range | 0x42ef3b-0x42ef7e 67 sha256:1e7ca906b17f01f914654418d9080305ae861ad1f47f4bdb429f134c89b8339a |
| System | 9 |
| File | 09_battles/0x42ef3b_UnitListNextByUnitNumber.md |
| Status | written |
| Build order | 0 |
| Tracker | 1002 |
| Rules | F20.5 |
| Arguments | stdcall ret 8; list:ptr@[ebp+8] (first unit record of a territory's invaders or defenders list, may be 0); after_number:i32@[ebp+0xc] (unit number to go past; -1 for the lowest) |
| Returns | ptr@eax the unit record in the list with the smallest unit number above after_number, or 0 when there is none |
| Reads | unit + 0x0 (u16 unit number), + 0x54 (ptr next unit record in the list) of each unit of the list |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x42ef7e BorderBattleOfCrossingArmiesFight; 0x42f142 InvaderColoniesPairBattleFight; 0x42f3cd TerritoryMainBattleSetUpAndRun; 0x42f5ee TerritoryBorderBattlesThenMainBattle |
| Data | none |
| Tests | T3-0x42ef3b-01 |

## What it does

Walks a unit list (next pointer + 0x54) and gives the unit whose unit number (+ 0x0) is the smallest one above the number given, so that calling it again with each result's number visits the list in unit-number order; 0 when no unit number is above it. The numbers are compared signed after zero extension, so all 16-bit numbers count as above -1.

## How it is used

The battle set-up routines (0x42ef7e, 0x42f142, 0x42f3cd, 0x42f5ee) start with -1 and then pass the last unit's number to scan a territory's invaders list (+ 0x7a) or defenders list (+ 0x76) in unit-number order (F20.5 .286617).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi              ; 0x42ef3b-0x42ef3f
i32 after_number = argument 2     # unit number to go past; -1 gives the lowest ; 0x42ef40
ptr best_unit = 0                                                ; 0x42ef43
i32 best_number = -1     # none found yet                       ; 0x42ef45
ptr unit = argument 1     # first unit record of the list       ; 0x42ef48
while unit != 0                                                  ; 0x42ef4b-0x42ef4d, 0x42ef6a-0x42ef6c
    if after_number < zx16(u16[unit + 0x0]) (signed)     # unit number above the one given ; 0x42ef4f-0x42ef54
        if best_number == -1 or best_number > zx16(u16[unit + 0x0]) (signed)     # unit number read again ; 0x42ef56-0x42ef60
            best_number = zx16(u16[unit + 0x0])                  ; 0x42ef62
            best_unit = unit                                     ; 0x42ef65
        end
    end
    unit = u32[unit + 0x54]     # next unit record in the list   ; 0x42ef67
end
if best_unit != 0                                                ; 0x42ef6e-0x42ef70
    return best_unit                                             ; 0x42ef72-0x42ef74
end
return 0                                                         ; 0x42ef76
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x42ef78-0x42ef7b
```
