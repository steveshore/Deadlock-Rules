# 0x44562e ReceiveUnitMove
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44562e |
| Name | ReceiveUnitMove |
| Range | 0x44562e-0x4456e2 180 sha256:528aa8a325de0ab65a2671e77e6c2b39109f359ddd9233cbb735601584c7f033 |
| System | 8 |
| File | 08_units_movement/0x44562e_ReceiveUnitMove.md |
| Status | written |
| Build order | 22 |
| Tracker | 1499;112 |
| Rules | M5 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 19 record) |
| Returns | none (eax is left as 0x422886, 0x430287 or 0x44540c left it) |
| Reads | 0x4f241e:ptr territory records, 0x6ce bytes each (the address is used as a number); 0x48028c:text DEBUG.TXT format 'Failed Move Unit ID #:%4X going to %s'; 0x4802b2:text DEBUG.TXT line 'NULL army in NetMoveUnit'; command + 0x12 (i16 unit number), + 0x14 (i16 destination territory number), + 0x16 (i16 came-from territory number, 0 none) |
| Writes | the unit and its territory lists through 0x422886; DEBUG.TXT through 0x4454cd, 0x430287 and 0x44540c |
| Random | none |
| Calls | 0x4454cd UnitFindByNumber; 0x422886 UnitMoveToTerritory; 0x461e8c; 0x430287 DebugLogMessageWrite; 0x44540c CommandFailureDebugLineWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 19, move a unit (spec M5, command table .176666): it finds the unit by its number (0x4454cd) and gives the move order 0x422886 with the destination territory and the came-from territory (none when its number is 0). A refused move only writes 'Failed Move Unit ID #:%4X going to %s' with the unit number and the destination's name to DEBUG.TXT; with no such unit it writes 'NULL army in NetMoveUnit' with the command's fields (0x44540c).

## How it is used

Its only caller is the command receiver 0x44717a (command 19); the sender 0x4456e2 moves the unit on its own machine and then sends the command.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x204; push ebx; push esi; push edi ; 0x44562e-0x445639
ptr command = argument 1     # command 19 record                 ; 0x44563a
u16 unit_number = u16[command + 0x12]                            ; 0x44563d
u16 destination_number = u16[command + 0x14]     # local_0x2     ; 0x445641-0x445645
u16 came_from_number = u16[command + 0x16]     # local_0x4; 0 = none   ; 0x445649-0x44564d
ptr unit = call 0x4454cd(sx16(unit_number))     # unit record with this number; 0 (and a DEBUG.TXT line) when none has it; the number is sign-extended ; 0x445651-0x44565a
if unit == 0                                                     ; 0x44565c-0x44565e
    call 0x44540c(0x4802b2, command)     # DEBUG.TXT line 'NULL army in NetMoveUnit' with the command's fields ; 0x4456ce-0x4456d4
else
    ptr came_from = 0                                                  ; 0x445660-0x445669
    if came_from_number != 0, came_from = 0x4f241e + sx16(came_from_number) * 0x6ce     # territory record; signed, lower 32 bits kept ; 0x44566b-0x445675
    ptr destination = 0x4f241e + sx16(destination_number) * 0x6ce     # territory record ; 0x44567c-0x445686
    i32 moved = UnitMoveToTerritory 0x422886(unit, destination, came_from)     # moves the unit on this machine if the move is legal; 1 moved, 0 refused ; 0x44567b, 0x44568c-0x44568e
    if moved == 0                                                ; 0x445693-0x445695
        ptr text = address of local_0x204     # 512-byte local text ; 0x4456b1
        call 0x461e8c(text, 0x48028c, sx16(unit_number), 0x4f241e + sx16(destination_number) * 0x6ce)     # C runtime sprintf: 'Failed Move Unit ID #:%4X going to %s', %s given the destination territory record (its name at + 0); cdecl, 16 bytes removed ; 0x445697-0x4456ac, 0x4456b7-0x4456bd
        DebugLogMessageWrite 0x430287(text)     # writes the text as a line of DEBUG.TXT ; 0x4456c0-0x4456c7
        return     # jumps to the frame exit                ; 0x4456cc
    end
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x4456d9-0x4456df
```
