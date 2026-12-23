# 0x423038 InvadersHoldOpenUnitOfOtherColony
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x423038 |
| Name | InvadersHoldOpenUnitOfOtherColony |
| Range | 0x423038-0x42306f 55 sha256:1714118e44323025389ad12ec96b04190329782bb1984323bd33e79763ce7231 |
| System | 2 |
| File | 02_turn_flow/0x423038_InvadersHoldOpenUnitOfOtherColony.md |
| Status | written |
| Build order | 1 |
| Tracker | 779 |
| Rules | F23.4 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record) |
| Returns | u32@eax 1 when an invader of another colony not on a covert mission is present, else 0 |
| Reads | territory + 0x7a (ptr first invader), + 0x20 (u8 owner); unit + 0x54 (ptr next unit), + 8 (u8 owner) |
| Writes | none |
| Random | none |
| Calls | 0x422ff1 UnitIsOnCovertMission |
| Called by | 0x4232da TerritoryCleanUpAfterBattle |
| Data | none |
| Tests |  |

## What it does

Tells whether a territory's invaders list holds a unit of another colony that is not on a covert mission (spec F23.4 .200254). It walks the invaders list (territory + 0x7a, linked through unit + 0x54) and returns 1 at the first unit whose owner (unit + 8) differs from the territory's owner (territory + 0x20) and for which the covert-mission check 0x422ff1 (mission 1 to 6) gives 0. Otherwise it returns 0.

The owners are compared as bytes, so an unowned territory (owner -1) counts every non-covert invader.

## How it is used

Its only caller is TerritoryCleanUpAfterBattle 0x4232da, which uses it to decide whether hostile invaders are still present after the battles.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi                     ; 0x423038-0x42303c
ptr territory = argument 1                                      ; 0x42303d
ptr unit = u32[territory + 0x7a]     # first invader            ; 0x423040
if unit == 0, go to none                                        ; 0x423043-0x423045
loop: if u8[unit + 8] owner == u8[territory + 0x20] owner, go to next ; 0x423047-0x42304d
if call 0x422ff1(unit) == 0     # not on a covert mission (1 to 6) ; 0x42304f-0x423057
    u32 result = 1; go to done                                  ; 0x423059-0x42305e
end
next: unit = u32[unit + 0x54]     # next unit in the list       ; 0x423060
if unit != 0, go to loop                                        ; 0x423063-0x423065
none: result = 0                                                ; 0x423067
done: return result     # in eax ; 0x423069
frame pop esi, ebx; pop ebp; ret 4 ; 0x423069-0x42306c
```
