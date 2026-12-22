# 0x422204 UnitListAddRecordFromFreeList
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422204 |
| Name | UnitListAddRecordFromFreeList |
| Range | 0x422204-0x42228d 137 sha256:5f8a43903b310ed8a89194fcdd387093a6f16e1910af0a53ffd919ddc3dc66e4 |
| System | 8 |
| File | 08_units_movement/0x422204_UnitListAddRecordFromFreeList.md |
| Status | written |
| Build order | 5 |
| Tracker | 759 |
| Rules | F12.3 |
| Arguments | stdcall ret 4; list_head:ptr@[ebp+8] (address of a unit list head, such as territory + 0x76 defenders or + 0x7a invaders) |
| Returns | ptr@eax the unit record taken from the free list and put first in the list (not cleared; it was cleared when freed), or 0 when the free list holds fewer than 2 records or its second record lies outside the unit records |
| Reads | 0x477944:ptr free list head (the code reaches it as 0x47792c + 0x18; 0x47792c starts the 6 guard 32-bit values that 0x422029 checks); 0x56545e:unit records, 560 of 0x5c bytes (the address is used as a number, the lowest valid record); 0x571d9e:end of the unit records (the address is used as a number); 0x477c36:text DEBUG.TXT line 'freeArmies[6] is invalid.'; list_head + 0 (ptr first unit); free head + 0x54 (ptr next free record) |
| Writes | 0x477944:ptr free list head (the code reaches it as 0x47792c + 0x18), moved to the next free record; new free head + 0x58 (ptr previous, set to 0); record + 0x54 (ptr next = the list's old first unit, or 0); old first unit + 0x58 (ptr previous = the record); list_head + 0 (ptr first unit = the record); DEBUG.TXT through 0x430287 |
| Random | none |
| Calls | 0x422029 UnitListValidateAll; 0x430287 DebugLogMessageWrite |
| Called by | 0x422656 UnitCreateInTerritory |
| Data | none |
| Tests |  |

## What it does

Takes the head of the unit free list, only when another free record follows it (so at most 559 units exist, spec F12.3), and puts it first in the given unit list; gives the record, or 0 when none can be taken. A next free record outside 0x56545e-0x571d9e writes 'freeArmies[6] is invalid.' to DEBUG.TXT and gives 0; the unit lists are checked before and after (0x422029, tests 2 and 3).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x422204-0x422209
ptr list_head = argument 1     # address of a list head, such as territory + 0x76 defenders or + 0x7a invaders ; 0x42220a
ptr free_list_block = 0x47792c     # 6 guard 32-bit values checked by 0x422029, then the free list head at + 0x18 (0x477944) ; 0x42220d
UnitListValidateAll 0x422029(2)     # unit list check, test 2 ; 0x422212-0x422214
if u32[free_list_block + 0x18] == 0, go to none_free     # no free record ; 0x422219-0x42221d
if u32[u32[free_list_block + 0x18] + 0x54] == 0, go to none_free     # the head is the last free record: it is never taken ; 0x42221f-0x422226
ptr next_free = u32[u32[free_list_block + 0x18] + 0x54]          ; 0x422228-0x42222b
if next_free < 0x56545e (unsigned) or u32[u32[free_list_block + 0x18] + 0x54] >= 0x571d9e (unsigned)     # the next free record lies outside the unit records ; 0x42222e-0x422240
    DebugLogMessageWrite 0x430287(0x477c36)     # DEBUG.TXT line 'freeArmies[6] is invalid.' ; 0x422242-0x422247
    return 0     # jumps to the frame exit                       ; 0x42224c-0x42224e
end
ptr record = u32[free_list_block + 0x18]     # the free list head is taken ; 0x422250
u32[free_list_block + 0x18] = u32[record + 0x54]     # the next free record becomes the head ; 0x422253-0x422256
u32[u32[free_list_block + 0x18] + 0x58] = 0     # the new head has no previous ; 0x422259-0x42225e
if u32[list_head] != 0     # the list is not empty               ; 0x422261-0x422264
    u32[record + 0x54] = u32[list_head]     # next = the list's old first unit ; 0x422266-0x422268
    u32[u32[list_head] + 0x58] = record     # the old first unit's previous = the record ; 0x42226b-0x422270
else
    u32[record + 0x54] = 0                                       ; 0x422272-0x422274
end
u32[list_head] = record     # the record becomes the list's first; its previous (+ 0x58) stays 0, as the free list head's always is ; 0x422277
UnitListValidateAll 0x422029(3)     # unit list check, test 3 ; 0x422279-0x42227b
return record     # jumps to the frame exit                      ; 0x422280-0x422282
none_free: return 0                                              ; 0x422284
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x422286-0x42228a
```
