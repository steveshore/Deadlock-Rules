# 0x41b659 WarMinisterUnassignedUnitCountInRegion
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41b659 |
| Name | WarMinisterUnassignedUnitCountInRegion |
| Range | 0x41b659-0x41b6aa 81 sha256:e7b90cde43383b440b02255d9287c72ef71b655227d9696fb234a6ef8296e002 |
| System | 12 |
| File | 12_computer_players/0x41b659_WarMinisterUnassignedUnitCountInRegion.md |
| Status | written |
| Build order | 0 |
| Tracker | 623 |
| Rules | F33.10 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8]; region:i32@[ebp+0xc] (land group number, territory + 0x5d8; the caller passes region record + 2); unit_class:i32@[ebp+0x10] (the caller passes 8, colonizer) |
| Returns | i32@eax the number of the player's units of that class in no task force standing in a territory of that land group |
| Reads | 0x56545e-0x571d9e unit records (560 of 0x5c bytes): unit + 7 (i8 class), + 8 (i8 owner), + 0x36 (u16 task force number + 1, 0 = none), + 0x3c (ptr territory); territory + 0x5d8 (i8 land group); 0x571d9e:end of the unit records (the address is used as a number, the loop end) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41b6aa WarMinisterColonizerExpandTaskForcesForm |
| Data | none |
| Tests |  |

## What it does

Counts the unit records whose class (+7) is the class given, whose owner (+8) is the player, that belong to no task force (+0x36 = 0) and whose territory (+0x3c) lies in the land group given (territory +0x5d8).

## How it is used

0x41b6aa (F33.10 .314877) forms Expand task forces for a region while this count of colonizers (class 8) in that region is not 0.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi, edi                 ; 0x41b659-0x41b65e
i32 unit_class = argument 3                                      ; 0x41b65f
i32 region = argument 2     # land group number, territory + 0x5d8 ; 0x41b662
i32 player = argument 1                                          ; 0x41b665
i32 count = 0                                                    ; 0x41b668
ptr unit = 0x56545e     # first unit record (560 records of 0x5c bytes) ; 0x41b66a
while unit < 0x571d9e (unsigned)     # 0x571d9e: end of the unit records; the jump goes to the test at the foot first ; 0x41b66f, 0x41b69a-0x41b69f
    if sx8(i8[unit + 7]) == unit_class     # class              ; 0x41b671-0x41b677
        if sx8(i8[unit + 8]) == player     # owner              ; 0x41b679-0x41b67f
            if u16[unit + 0x36] == 0     # in no task force      ; 0x41b681-0x41b686
                ptr territory = u32[unit + 0x3c]     # the territory the unit stands in ; 0x41b688
                if sx8(i8[territory + 0x5d8]) == region     # its land group ; 0x41b68b-0x41b694
                    count = count + 1                            ; 0x41b696
                end
            end
        end
    end
    unit = unit + 0x5c                                           ; 0x41b697
end
return count                                                     ; 0x41b6a1
frame pop edi, esi, ebx; pop ebp; ret 0xc                        ; 0x41b6a3-0x41b6a7
```
