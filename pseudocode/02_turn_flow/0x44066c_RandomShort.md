# 0x44066c RandomShort
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44066c |
| Name | RandomShort |
| Range | 0x44066c-0x440678 12 sha256:117d0130ee78e488288ee60ef2abcf6136f30e3a532f5f97992caf08e1e03594 |
| System | 2 |
| File | 02_turn_flow/0x44066c_RandomShort.md |
| Status | written |
| Build order | 1 |
| Tracker | 1371 |
| Rules | Formulas 30; Developer labels (.203002) |
| Arguments | stdcall ret 4; unused:u32@[ebp+8] (never read) |
| Returns | u32@eax random number 0 to 32,767 |
| Reads | none |
| Writes | none |
| Random | second generator x1 @0x44066f |
| Calls | 0x4636e0 SecondGeneratorNextShort |
| Called by | 0x42fbd6 EndOfTurnBattlesStep; 0x44195c GameVariablesReset; 0x4423ce NetworkSynchronizationWaitLoop; 0x44253e; 0x446667 ReceiveSynchronizationRandomNumberCheck |
| Data | none |
| Tests | T3-0x44066c-01 |

## What it does

Returns a short random number, from 0 to 32,767, by calling SecondGeneratorNextShort (spec F30 .428165). The routine takes one argument and removes it (`ret 4`), but it never reads it.

## How it is used

It draws the game seed when the game records are reset (0x441965 in 0x44195c, stored at 0x4ed504), every turn the 32 battle record seeds (0x42fbf7 in 0x42fbd6 EndOfTurnBattlesStep, into the 16-bit value at 0x4d03c4 + 0x68 × record), and in a network game the synchronization numbers: the host's (0x44243a in 0x4423ce, which does nothing outside a network game, 0x4423de) and the other machines' (0x4466a6 in 0x446667 ReceiveSynchronizationRandomNumberCheck). The world seeds are not drawn through it: game setup calls SecondGeneratorNextShort directly (0x4416ed, 0x4416f7). Its call at 0x44254a sits in 0x44253e, debug code that nothing calls.

## Pseudocode

```
frame push ebp; mov ebp, esp      # the argument [ebp + 8] is never read ; 0x44066c-0x44066d
u32 result = SecondGeneratorNextShort()   # 0x4636e0, 0..32767  ; 0x44066f
return result                                                    ; 0x440675
frame pop ebp; ret 4 (removes the argument), returns result     ; 0x440674-0x440675
```
