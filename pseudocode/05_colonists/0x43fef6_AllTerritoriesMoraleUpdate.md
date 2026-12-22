# 0x43fef6 AllTerritoriesMoraleUpdate
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43fef6 |
| Name | AllTerritoriesMoraleUpdate |
| Range | 0x43fef6-0x43ff3c 70 sha256:45056e0bf9e9ea0224dd915fe6c715d8c3d754cc8787abca5c7b0775c1d55fcb |
| System | 5 |
| File | 05_colonists/0x43fef6_AllTerritoriesMoraleUpdate.md |
| Status | written |
| Build order | 5 |
| Tracker | 1362;181;234 |
| Rules | Formulas 6 |
| Arguments | stdcall ret 4; store:u32@[ebp+8] (nonzero: store the new morale; both callers pass 1) |
| Returns | none |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x47fb68:i16 territory count; territory + 0x20 (i8 owner, -1 none) |
| Writes | territory + 0x27 (u8 current morale, low byte of 0x43fd2c's result, only when store is nonzero) |
| Random | none |
| Calls | 0x43fd2c MoraleForecastOfTerritory |
| Called by | 0x4404a9 EconomyStepOfTurn; 0x442dd1 MainRoutineAndTurnLoop |
| Data | none |
| Tests |  |

## What it does

For every territory from record 0 through the last (territory count) that has an owner, works out the new morale with 0x43fd2c and, when the argument is nonzero, stores it as the territory's current morale (+ 0x27).

## How it is used

Step L-13 of the economy step 0x4404a9 (called at 0x4405e1), and the main routine 0x442dd1 at 0x443127 (its call 31, outside the economy step); both pass 1, so the store argument is never 0 in play.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x43fef6-0x43fefa
u32 store = argument 1     # 1 at both call sites                ; 0x43fefb
ptr territory = 0x4f241e     # territory record 0                ; 0x43fefe
go to test                                                       ; 0x43ff03
loop: if sx8(i8[territory + 0x20]) != -1     # the territory has an owner ; 0x43ff05-0x43ff0a
    i32 morale = MoraleForecastOfTerritory 0x43fd2c(territory)     # 0 to 100 ; 0x43ff0c-0x43ff0d
    if store != 0, u8[territory + 0x27] = trunc8(morale)     # current morale ; 0x43ff12-0x43ff16
end
territory = territory + 0x6ce                                    ; 0x43ff19
test: if territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned), go to loop     # through the last territory (territory count) ; 0x43ff1f-0x43ff34
frame pop esi; pop ebx; pop ebp; ret 4                           ; 0x43ff36-0x43ff39
```
