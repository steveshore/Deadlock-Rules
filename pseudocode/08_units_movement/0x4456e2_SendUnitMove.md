# 0x4456e2 SendUnitMove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4456e2 |
| Name | SendUnitMove |
| Range | 0x4456e2-0x44572c 74 sha256:f67129011ae17a5754d5e0a400a0eac33b474c3cb9e7cf99a2d2dc826581ebd9 |
| System | 8 |
| File | 08_units_movement/0x4456e2_SendUnitMove.md |
| Status | written |
| Build order | 23 |
| Tracker | 1500 |
| Rules | F20.5; M5 |
| Arguments | stdcall ret 0xc; unit:ptr@[ebp+8] (unit record); destination:ptr@[ebp+0xc] (destination territory record); came_from:ptr@[ebp+0x10] (territory record the move stores in unit + 0x40, or 0) |
| Returns | i32@eax 1 when 0x422886 moved the unit, 0 when it refused the move |
| Reads | unit + 0 (u16 unit number), + 0x8 (i8 owner); destination + 0x1a (i16 territory number); came_from + 0x1a (i16 territory number) |
| Writes | the unit and its territory lists through 0x422886; the network command through 0x446945 |
| Random | none |
| Calls | 0x422886 UnitMoveToTerritory; 0x446945 SendCommand |
| Called by | 0x412293 UnitMoveTowardDestination |
| Data | none |
| Tests |  |

## What it does

Gives a unit a move order on this machine (0x422886) and, when the move was made, sends command 19 (0x446945: owner, unit number, destination territory number, came-from territory number or 0) so the other machines make the same move (spec M5, F20.5 .286314).

## How it is used

Called by the move order 0x412293; its receiver is 0x44562e. 0x446945 sends nothing when the game is not networked.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4456e2-0x4456e7
ptr came_from = argument 3     # territory record stored in unit + 0x40, or 0 ; 0x4456e8
ptr unit = argument 1     # unit record                          ; 0x4456eb
i32 moved = UnitMoveToTerritory 0x422886(unit, argument 2, came_from)     # moves the unit on this machine if the move is legal; 1 moved, 0 refused ; 0x4456ee-0x4456f8
if moved != 0                                                    ; 0x4456fa-0x4456fc
    i32 came_from_number = 0                                           ; 0x4456fe-0x445704
    if came_from != 0, came_from_number = sx16(i16[came_from + 0x1a])     # territory number ; 0x445706
    ptr destination = argument 2     # destination territory record ; 0x44570b
    SendCommand 0x446945(sx8(i8[unit + 0x8]), 0x13, zx16(u16[unit + 0]), sx16(i16[destination + 0x1a]), came_from_number)     # sends command 19 (owner, unit number, destination number, came_from number) to the other machines; nothing when the game is not networked ; 0x44570a, 0x44570e-0x44571e
end
return moved                                                     ; 0x445723
frame pop edi; pop esi; pop ebx; pop ebp; ret 0xc                ; 0x445725-0x445729
```
