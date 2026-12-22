# 0x42212f UnitRecordsClearAndChainFreeList
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42212f |
| Name | UnitRecordsClearAndChainFreeList |
| Range | 0x42212f-0x422191 98 sha256:28ea646dbc9105efdbf4b0649038adf812f882e31890cf1c08b953ad927fd0ad |
| System | 8 |
| File | 08_units_movement/0x42212f_UnitRecordsClearAndChainFreeList.md |
| Status | written |
| Build order | 0 |
| Tracker | 757 |
| Rules | F12.3 + F27.2 |
| Arguments | cdecl, no arguments |
| Returns | none |
| Reads | none |
| Writes | 0x56545e-0x571d9e:unit records, 560 of 0x5c bytes, every byte set to 0, then + 0x54 (ptr next) and + 0x58 (ptr previous) of each; 0x477944:ptr free list head |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x44195c GameVariablesReset |
| Data | none |
| Tests | T3-0x42212f-01 |

## What it does

Clears all 560 unit records (51,520 bytes from 0x56545e, by 0x45f34c) and chains them in address order into one doubly linked free list: each record's next (+ 0x54) is the following record and its previous (+ 0x58) the one before, 0 at the two ends; the free list head 0x477944 becomes record 0 (F12.3).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x42212f-0x422133
ptr records = 0x56545e     # unit records, 560 of 0x5c bytes, to 0x571d9e ; 0x422134
call 0x45f34c(records, 0, 0xc940)     # fill 51,520 bytes (all 560 records) with 0; cdecl ; 0x422139-0x422146
i32 index = 0                                                    ; 0x422149
ptr record = records                                             ; 0x42214b
while index < 560 (signed)     # tested at the end of each pass; the first pass always runs ; 0x422180-0x422185
    if index == 559                                              ; 0x42214d-0x422152
        u32[record + 0x54] = 0     # the last record has no next ; 0x422161-0x422163
    else
        u32[record + 0x54] = index * 0x5c + (records + 0x5c)     # next = the following record; signed, lower 32 bits kept ; 0x422154-0x42215f
    end
    if index == 0                                                ; 0x422166-0x422168
        u32[record + 0x58] = 0     # the first record has no previous ; 0x422177-0x422179
    else
        u32[record + 0x58] = index * 0x5c + (records - 0x5c)     # previous = the record before; signed, lower 32 bits kept ; 0x42216a-0x422175
    end
    index = index + 1                                            ; 0x42217c
    record = record + 0x5c                                       ; 0x42217d
end
u32[0x477944] = records     # free list head = record 0          ; 0x422187
frame pop esi; pop ebx; pop ebp; ret                             ; 0x42218d-0x422190
```
