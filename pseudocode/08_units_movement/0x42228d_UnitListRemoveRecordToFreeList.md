# 0x42228d UnitListRemoveRecordToFreeList
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42228d |
| Name | UnitListRemoveRecordToFreeList |
| Range | 0x42228d-0x422318 139 sha256:b559b9460e269f33b981684daa709b6e4e66327d6b9da9aa535bb7cd853069fa |
| System | 8 |
| File | 08_units_movement/0x42228d_UnitListRemoveRecordToFreeList.md |
| Status | written |
| Build order | 5 |
| Tracker | 760 |
| Rules | F12.3 |
| Arguments | stdcall ret 8; unit:ptr@[ebp+8] (unit record); list_head:ptr@[ebp+0xc] (address of the unit list head that holds it, territory + 0x76 defenders or + 0x7a invaders) |
| Returns | none (eax is left as its last callee left it) |
| Reads | 0x477944:ptr free list head (the code reaches it as 0x47792c + 0x18; 0x47792c starts the 6 guard 32-bit values that 0x422029 checks); 0x477c50:text DEBUG.TXT line 'Freeing an invalid ARMY.'; list_head + 0 (ptr first unit); entry + 0x54 (ptr next unit); unit + 0x54 (ptr next), + 0x58 (ptr previous) |
| Writes | previous unit + 0x54 (ptr next); next unit + 0x58 (ptr previous); list_head + 0 (ptr first unit, when the unit was first); unit + 0 to + 0x5b (all 92 bytes set to 0, then + 0x54 ptr next = the old free head, + 0x58 ptr previous = 0); old free head + 0x58 (ptr previous = the unit); 0x477944:ptr free list head (the code reaches it as 0x47792c + 0x18) = the unit; DEBUG.TXT through 0x430287 |
| Random | none |
| Calls | 0x422029 UnitListValidateAll; 0x45f34c; 0x430287 DebugLogMessageWrite |
| Called by | 0x4227fb UnitRemoveWithCargo |
| Data | none |
| Tests | T3-0x42228d-01 |

## What it does

Removes a unit from its unit list, clears its 92-byte record (0x45f34c) and puts it first on the unit free list (spec F12.3). When the list does not hold the unit it only writes 'Freeing an invalid ARMY.' to DEBUG.TXT; the unit lists are checked before and after (0x422029, tests 4 and 5).

## How it is used

Called by 0x4227fb with the territory's defender list when it holds the unit (UnitListContainsUnit 0x42277d), else with the invader list.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x42228d-0x422292
ptr list_head = argument 2     # address of a list head, such as territory + 0x76 defenders or + 0x7a invaders ; 0x422293
ptr unit = argument 1                                            ; 0x422296
ptr free_list_block = 0x47792c     # 6 guard 32-bit values checked by 0x422029, then the free list head at + 0x18 (0x477944) ; 0x422299
UnitListValidateAll 0x422029(4)     # unit list check, test 4 ; 0x42229e-0x4222a0
ptr entry = u32[list_head]     # first unit of the list          ; 0x4222a5
while entry != 0     # tested before the first pass at 0x4222a7-0x4222a9 and after each pass at 0x422303-0x422305 ; 0x4222a7-0x4222a9, 0x422303-0x422305
    if unit == entry                                             ; 0x4222ab-0x4222ad
        if u32[unit + 0x58] != 0, u32[u32[unit + 0x58] + 0x54] = u32[unit + 0x54]     # the previous unit's next skips the unit ; 0x4222af-0x4222bb
        if u32[unit + 0x54] != 0, u32[u32[unit + 0x54] + 0x58] = u32[unit + 0x58]     # the next unit's previous skips the unit ; 0x4222be-0x4222ca
        if unit == u32[list_head], u32[list_head] = u32[unit + 0x54]     # the unit was the list's first ; 0x4222cd-0x4222d4
        call 0x45f34c(unit, 0, 0x5c)     # fill the 92-byte record with 0; cdecl ; 0x4222d6-0x4222e0
        u32[unit + 0x54] = u32[free_list_block + 0x18]     # next = the old free list head ; 0x4222e3-0x4222e6
        u32[unit + 0x58] = 0                                     ; 0x4222e9-0x4222eb
        u32[u32[free_list_block + 0x18] + 0x58] = unit     # the old head's previous = the record ; 0x4222ee-0x4222f1
        u32[free_list_block + 0x18] = unit     # the record becomes the free list head ; 0x4222f4
        UnitListValidateAll 0x422029(5)     # unit list check, test 5 ; 0x4222f7-0x4222f9
        return     # jumps to the frame exit                     ; 0x4222fe
    end
    entry = u32[entry + 0x54]     # next unit of the list        ; 0x422300
end
DebugLogMessageWrite 0x430287(0x477c50)     # DEBUG.TXT line 'Freeing an invalid ARMY.'; the record is left as it was ; 0x422307-0x42230c
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x422311-0x422315
```
