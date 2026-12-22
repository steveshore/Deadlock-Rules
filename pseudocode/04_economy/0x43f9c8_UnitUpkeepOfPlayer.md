# 0x43f9c8 UnitUpkeepOfPlayer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43f9c8 |
| Name | UnitUpkeepOfPlayer |
| Range | 0x43f9c8-0x43fa10 72 sha256:9be7f29e124a15fc62b169cacd1d7589f24291b78166d6cebcabce75c05e905d |
| System | 4 |
| File | 04_economy/0x43f9c8_UnitUpkeepOfPlayer.md |
| Status | written |
| Build order | 4 |
| Tracker | 1352 |
| Rules | Formulas 32 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | i32@eax the sum of the unit table upkeep of every unit record whose owner byte is the player |
| Reads | 0x4de8e8:i32 unit order list, 560 record numbers (rebuilt by 0x442be2); 0x56545e:unit records, 560 of 0x5c bytes, to 0x571d9e (the address is used as a number); 0x49854e:i8 unit table upkeep (table 0x498540 + 0xe, 24-byte records); unit + 6 (i8 type), + 8 (i8 owner) |
| Writes | none (0x442be2 rebuilds the unit order list) |
| Random | none |
| Calls | 0x442be2 UnitOrderListBuild |
| Called by | 0x411652 SenatorBobTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn; 0x43f4b5 ColonySummaryBuild |
| Data | units.csv |
| Tests | T3-0x43f9c8-01 |

## What it does

Rebuilds the unit order list (0x442be2) and adds up the upkeep (unit table byte 14) of every one of the 560 unit records whose owner is the player. It does not test the type for a free record, so a free record whose owner byte equals the player adds the upkeep of type 0.

## How it is used

The computer players' turn routines take this sum out of the pool's credits (0x411652, 0x411b81, 0x411d33, 0x411f14; spec F33.16), and the colony summary 0x43f4b5 subtracts it from the credits (spec .344005).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x43f9c8-0x43f9cc
i32 player = argument 1     # player number                      ; 0x43f9cd
i32 upkeep = 0                                                   ; 0x43f9d0
call 0x442be2()     # rebuild the unit order list 0x4de8e8       ; 0x43f9d2
i32 index = 0                                                    ; 0x43f9d7
loop: ptr unit = 0x56545e + i32[0x4de8e8 + index * 4] * 0x5c     # unit record of list entry index ; 0x43f9d9-0x43f9e1
if player == sx8(i8[unit + 8])     # owner                       ; 0x43f9e7-0x43f9ed
    upkeep = upkeep + sx8(i8[0x49854e + sx8(i8[unit + 6]) * 24])     # unit table upkeep of the unit's type ; 0x43f9ef-0x43f9fe
end
index = index + 1                                                ; 0x43fa00
if index < 560 (signed), go to loop                              ; 0x43fa01-0x43fa06
return upkeep                                                    ; 0x43fa08
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x43fa0a-0x43fa0d
```
