# 0x4289b2 BuildingRecordsClearAndChain
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4289b2 |
| Name | BuildingRecordsClearAndChain |
| Range | 0x4289b2-0x428a36 132 sha256:13d59401eefe68ae255a53425fee17ec31e2d77878141bab685102b418481a81 |
| System | 3 |
| File | 03_territories/0x4289b2_BuildingRecordsClearAndChain.md |
| Status | written |
| Build order | 0 |
| Tracker | 912 |
| Rules | G12 |
| Arguments | cdecl, no arguments read |
| Returns | none (eax is left 0) |
| Reads | none |
| Writes | 0x521e3e-0x56545e building records (1,000 of 0x114 bytes; the address is also used as a number): all bytes 0, then + 0x10c (ptr next: the following record, 0 for record 999) and + 0x110 (ptr previous: the record before, 0 for record 0); 0x4bf914:ptr head of the free list of building records (record 0); 0x4bf918:ptr head of the list of building records in use (0) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x44195c GameVariablesReset |
| Data | none |
| Tests | T3-0x4289b2-01 |

## What it does

Sets all 1,000 building records (276 bytes each, 0x521e3e) to 0 and chains them in array order into one free list (+ 0x10c next, + 0x110 previous), headed by record 0 (0x4bf914); the list in use (0x4bf918) is made empty (spec G12).

## How it is used

Called by the new-game set-up 0x44195c.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4289b2-0x4289b6
ptr records = 0x521e3e     # building records: 1,000 of 0x114 (276) bytes ; 0x4289b7
call 0x45f34c(records, 0, 0x43620)     # memset: all 1,000 records (276,000 bytes) to 0; cdecl ; 0x4289bc-0x4289c9
i32 index = 0                                                    ; 0x4289cc
ptr record = records                                             ; 0x4289ce
while index < 1000 (signed)     # first pass entered without the test; tested at the loop end ; 0x428a1e-0x428a23
{
    if index != 999                                              ; 0x4289d0-0x4289d5
        u32[record + 0x10c] = records + 0x114 + index * 0x114     # next = the following record ; 0x4289d7-0x4289eb
    else
        u32[record + 0x10c] = 0     # the last record has no next ; 0x4289ed-0x4289ef
    end
    if index != 0                                                ; 0x4289f5-0x4289f7
        u32[record + 0x110] = records - 0x114 + index * 0x114     # previous = the record before ; 0x4289f9-0x428a0d
    else
        u32[record + 0x110] = 0     # the first record has no previous ; 0x428a0f-0x428a11
    end
    index = index + 1                                            ; 0x428a17
    record = record + 0x114                                      ; 0x428a18
}
u32[0x4bf914] free_head = records     # the free list is all 1,000 records, from record 0 ; 0x428a25
u32[0x4bf918] used_head = 0     # no record in use               ; 0x428a2b-0x428a2d
frame pop esi; pop ebx; pop ebp; ret                             ; 0x428a32-0x428a35
```
