# 0x43c4a4 ResourceBonusSquareAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c4a4 |
| Name | ResourceBonusSquareAdd |
| Range | 0x43c4a4-0x43c515 113 sha256:119b9487bdba02a24bd1c323515b51a9db374d4fc880fd92a827891036d6157b |
| System | 10 |
| File | 10_missions_events/0x43c4a4_ResourceBonusSquareAdd.md |
| Status | written |
| Build order | 2 |
| Tracker | 1294 |
| Rules | F15.7 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); resource:i32@[ebp+0xc] (bonus resource code 1 food, 2 energy, 3 wood, 4 iron, 6 endurium) |
| Returns | i32@eax 1 when a square got the bonus, 0 when no square fits |
| Reads | 0x47f2ec:i32 square type each bonus needs, 7 32-bit values by resource code; territory + 0x142 + 32 x square (i16 square type, low 12 bits), + 0x144 + 32 x square (u8 bonus) |
| Writes | territory + 0x144 + 32 x square (u8 bonus = resource code) |
| Random | second generator x1 @0x43c4b7 |
| Calls | 0x440678 RandomBelowLimit |
| Called by | 0x4480bf EventHandlerNewBonus; 0x451365 MissionPassResultsApply |
| Data | events.json#tables.bonus_kinds |
| Tests | T3-0x43c4a4-01 |

## What it does

Starts at a random square 0 to 35 and walks forward, wrapping from 35 to 0, to the first square whose type (low 12 bits of square record + 2) is the one the resource needs (table 0x47f2ec) and that has no bonus; that square's bonus byte is set to the resource code and 1 is returned; 0 after a full round with none.

## How it is used

Draw order: one draw of its own, RandomBelowLimit(36, 'AddB') at 0x43c4b7 for the starting square; both callers draw the bonus kind first with RandomBelowLimit(5): the new-resources event 0x4480bf ('Bonus2' at 0x448100) and Shaman Dance in 0x451365 ('Shaman' at 0x451808, after its 'Shaman' success roll at 0x4517e9).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x43c4a4-0x43c4a9
i32 resource = argument 2     # bonus resource code: 1 food, 2 energy, 3 wood, 4 iron, 6 endurium ; 0x43c4aa
ptr territory = argument 1                                       ; 0x43c4ad
i32 start = RandomBelowLimit 0x440678(36, "AddB")     # 0 to 35  ; 0x43c4b0-0x43c4bc
i32 square = start                                               ; 0x43c4be
i32 needed_type = i32[0x47f2ec + resource * 4]     # square type the bonus needs, by resource code ; 0x43c4c0
while start != square     # tested at the end of each pass; the first pass always runs ; 0x43c508-0x43c50a
{
    if sx16(i16[territory + 0x142 + square * 32]) & 0xfff == needed_type     # square record + 2: square type (low 12 bits) ; 0x43c4c7-0x43c4dc
        if u8[territory + 0x144 + square * 32] == 0     # square record + 4: no bonus yet ; 0x43c4de-0x43c4eb
            u8[territory + 0x144 + square * 32] = trunc8(resource)     # the square gets the bonus ; 0x43c4ed-0x43c4f2
            return 1     # jumps to the frame exit               ; 0x43c4f9-0x43c4fe
        end
    end
    square = square + 1                                          ; 0x43c500
    if square >= 36 (signed), square = 0     # wraps round       ; 0x43c501-0x43c506
}
return 0     # no square fits                                    ; 0x43c50c
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x43c50e-0x43c512
```
