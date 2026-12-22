# 0x41e8ff ComputerTaskForceEscortTransportFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41e8ff |
| Name | ComputerTaskForceEscortTransportFind |
| Range | 0x41e8ff-0x41e988 137 sha256:e3f0af443b5e213ef13e98fdd8d7ed86455713db8d4d5797660eb9b7350b2e2f |
| System | 12 |
| File | 12_computer_players/0x41e8ff_ComputerTaskForceEscortTransportFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 690 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; task_force:ptr@[ebp+8] (task force record); lead:ptr@[ebp+0xc] (unit record of the first member) |
| Returns | ptr@eax the Sea Transport to escort (unit record), or 0 when there is none |
| Reads | task_force+0x1c:ptr unit escorted last time (0 none); 0x56545e-0x571d9e:unit records, 560 of 0x5c bytes (both addresses used as numbers for the loop); unit+0x6:i8 type (12 Sea Transport); unit+0x7:i8 class (3 aircraft); unit+0x8:u8 owner; unit+0x36:u16 computer task force; unit+0x3c:ptr current territory; territory+0x22:u8 continent number; 0x571d9e:end of the unit records (the address is used as a number, the loop end) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41eaf4 ComputerTaskForceOwnSeasAction |
| Data | none |
| Tests | T3-0x41e8ff-01 |

## What it does

Picks the Sea Transport an OwnSeas task force escorts: the one in the task force's + 0x1c when it is still a type 12 unit of the lead's owner, belongs to a task force (+ 0x36 not 0) and is on the lead's continent (any continent when the lead is class 3, an aircraft); else the first unit record that meets the same tests; else 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41e8ff-0x41e902
ptr lead = argument 2     # lead unit record (first member)      ; 0x41e903
ptr task_force = argument 1                                      ; 0x41e906
if u32[task_force + 0x1c] != 0     # the transport escorted last time ; 0x41e909-0x41e90d
    ptr unit = u32[task_force + 0x1c]                            ; 0x41e90f
    if sx8(i8[unit + 0x6]) == 12 and u8[unit + 0x8] == u8[lead + 0x8]     # a Sea Transport of the lead's owner ; 0x41e912-0x41e921
        # same continent as the lead (territory + 0x22 of the current territories + 0x3c), or the lead is class 3 (aircraft)
        if u8[u32[unit + 0x3c] + 0x22] == u8[u32[lead + 0x3c] + 0x22] or sx8(i8[lead + 0x7]) == 3 ; 0x41e923-0x41e938
            if u16[unit + 0x36] != 0, return unit     # in a task force; jumps to the frame exit ; 0x41e93a-0x41e93f
        end
    end
end
unit = 0x56545e     # unit records, 560 of 0x5c bytes            ; 0x41e941
while unit < 0x571d9e (unsigned)     # tested at 0x41e97a, entered there ; 0x41e946, 0x41e97a-0x41e97f
    if sx8(i8[unit + 0x6]) == 12 and u8[unit + 0x8] == u8[lead + 0x8]     # a Sea Transport of the lead's owner ; 0x41e948-0x41e957
        if u8[u32[unit + 0x3c] + 0x22] == u8[u32[lead + 0x3c] + 0x22] or sx8(i8[lead + 0x7]) == 3     # same continent, or the lead is an aircraft ; 0x41e959-0x41e96e
            if u16[unit + 0x36] != 0, return unit     # in a task force; jumps to the frame exit ; 0x41e970-0x41e975
        end
    end
    unit = unit + 0x5c                                           ; 0x41e977
end
return 0                                                         ; 0x41e981
frame pop ebx; pop ebp; ret 8                                    ; 0x41e983-0x41e985
```
