# 0x422191 UnitFreeListRebuildAfterLoad
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x422191 |
| Name | UnitFreeListRebuildAfterLoad |
| Range | 0x422191-0x422204 115 sha256:894c5a99bfc6c1e83bdd51572e080710f7b492ccea08ea1a8c47d40826d3aee8 |
| System | 8 |
| File | 08_units_movement/0x422191_UnitFreeListRebuildAfterLoad.md |
| Status | written |
| Build order | 5 |
| Tracker | 758 |
| Rules | F12.3 |
| Arguments | cdecl, no arguments |
| Returns | none (eax is left as 0x422029 left it) |
| Reads | 0x56545e-0x571d9e:unit records, 560 of 0x5c bytes, + 6 (u8 type, 0 = record free); 0x477944:ptr free list head |
| Writes | 0x477944:ptr free list head (the first record whose type is 0); 0x56545e-0x571d9e:unit records from the first free one to record 559, + 0x54 (ptr next) and + 0x58 (ptr previous); 0x571d96:ptr map unit + 0x54 next of record 559 (the code writes 0x56545e + 0xc938), set to 0 |
| Random | none |
| Calls | 0x422029 UnitListValidateAll |
| Called by | 0x438340 BuildingAndUnitListsRebuildAfterLoad |
| Data | none |
| Tests |  |

## What it does

After a load, makes the free list of unit records (spec F12.3): the head 0x477944 becomes the first record whose type byte (+ 6) is 0, and every record from that one to record 559 is chained in address order through next (+ 0x54) and previous (+ 0x58), with 0 at the two ends. The records before the first free one are left as they are, then the unit lists are checked (0x422029, test 1).

## How it is used

Called by the load 0x438340, after the saved records in use have been put at the start of the array.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x422191-0x422194
ptr records = 0x56545e     # unit records, 560 of 0x5c bytes, to 0x571d9e ; 0x422195
i32 index = 0                                                    ; 0x42219a
while index < 560 (signed)     # the jump at 0x42219c enters the loop at this test ; 0x42219c, 0x42219f-0x4221a4
    if u8[records + index * 0x5c + 6] type == 0, go to found     # the first free record; index x 0x17 x 4 = index x 0x5c ; 0x4221a6-0x4221ae
    index = index + 1                                            ; 0x42219e
end
found: u32[0x477944] free_list_head = index * 0x5c + records     # signed, lower 32 bits kept; one past the last record when all 560 are in use ; 0x4221b0-0x4221b5
if index < 560 (signed)                                          ; 0x4221bb-0x4221c0
    while index < 560 (signed)     # tested at the end of each pass; the first pass always runs ; 0x4221e1-0x4221e6
        u32[records + index * 0x5c + 0x54] = index * 0x5c + (records + 0x5c)     # next = the following record (for record 559 one past the last, cleared below); signed, lower 32 bits kept ; 0x4221c2-0x4221cd
        u32[records + index * 0x5c + 0x58] = index * 0x5c + (records - 0x5c)     # previous = the record before (for the first free one, cleared below); signed, lower 32 bits kept ; 0x4221d1-0x4221dc
        index = index + 1                                        ; 0x4221e0
    end
end
ptr head = u32[0x477944]     # free list head                    ; 0x4221e8
u32[head + 0x58] = 0     # the head has no previous; with all 560 records in use (a saved count of 560, which the writer never makes, F12.3) the head is 0x571d9e and this writes 0 at 0x571df6, past the unit records              ; 0x4221ed-0x4221ef
u32[records + 0xc938] = 0     # record 559 + 0x54: the last record has no next ; 0x4221f2-0x4221f4
UnitListValidateAll 0x422029(1)     # unit list check, test 1 ; 0x4221fa-0x4221fc
frame pop ebx; pop ebp; ret                                      ; 0x422201-0x422203
```
