# 0x43c515 ResourceBonusSquareRemove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43c515 |
| Name | ResourceBonusSquareRemove |
| Range | 0x43c515-0x43c563 78 sha256:c248762b9c428551e7afe91f1d503b85b4bea163918eccb017df40c64bd0c297 |
| System | 10 |
| File | 10_missions_events/0x43c515_ResourceBonusSquareRemove.md |
| Status | written |
| Build order | 2 |
| Tracker | 1295 |
| Rules | F15.7 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); resource:i32@[ebp+0xc] (bonus resource code 1 food, 2 energy, 3 wood, 4 iron, 6 endurium) |
| Returns | i32@eax 1 when a bonus was removed, 0 when no square holds it |
| Reads | territory + 0x144 + 32 x square (i8 bonus) |
| Writes | territory + 0x144 + 32 x square (u8 bonus = 0) |
| Random | second generator x1 @0x43c523 |
| Calls | 0x440678 RandomBelowLimit |
| Called by | 0x44813d EventHandlerNoBonus |
| Data | none |
| Tests | T3-0x43c515-01 |

## What it does

Starts at a random square 0 to 35 and walks forward, wrapping from 35 to 0, to the first square whose bonus byte (signed) equals the resource code; that bonus is set to 0 and 1 is returned; 0 after a full round with none.

## How it is used

Draw order: one draw of its own, RandomBelowLimit(36, 'RemoveB') at 0x43c523 for the starting square; its caller, the faulty-scan event 0x44813d, draws the bonus kind first with RandomBelowLimit(5, 'NoBonus2') at 0x44817e.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x43c515-0x43c518
ptr territory = argument 1                                       ; 0x43c519
i32 start = RandomBelowLimit 0x440678(36, "RemoveB")     # 0 to 35 ; 0x43c51c-0x43c528
i32 square = start                                               ; 0x43c52a
while start != square     # tested at the end of each pass; the first pass always runs ; 0x43c558-0x43c55a
{
    if sx8(i8[territory + 0x144 + square * 32]) == argument 2     # square record + 4: the bonus resource code ; 0x43c52c-0x43c53c
        u8[territory + 0x144 + square * 32] = 0     # the bonus is removed ; 0x43c53e-0x43c541
        return 1     # jumps to the frame exit                   ; 0x43c549-0x43c54e
    end
    square = square + 1                                          ; 0x43c550
    if square >= 36 (signed), square = 0     # wraps round       ; 0x43c551-0x43c556
}
return 0     # no square holds that bonus                        ; 0x43c55c
frame pop ebx; pop ebp; ret 8                                    ; 0x43c55e-0x43c560
```
