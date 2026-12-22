# 0x428ad8 BuildingRecordTake
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x428ad8 |
| Name | BuildingRecordTake |
| Range | 0x428ad8-0x428b39 97 sha256:ce132ff733b13f0c1c73d4b49b888847d7a8542c05002f468d2e0ce0de10b52e |
| System | 3 |
| File | 03_territories/0x428ad8_BuildingRecordTake.md |
| Status | written |
| Build order | 0 |
| Tracker | 914 |
| Rules | G12 |
| Arguments | none |
| Returns | ptr@eax the building record taken (head of the list in use now), or 0 when the head of the free list is its last record |
| Reads | 0x4bf914:ptr head of the free list of building records; 0x4bf918:ptr head of the list of building records in use; record + 0x10c (ptr next) |
| Writes | 0x4bf914:ptr head of the free list (the next free record); 0x4bf918:ptr head of the list in use (the record taken); new free head + 0x110 (ptr previous = 0); taken record + 0x10c (ptr next = the old head of the list in use, or 0); old head of the list in use + 0x110 (ptr previous = the record taken) |
| Random | none |
| Calls | none |
| Called by | 0x429329 BuildingStart; 0x4294c2 AutomaticBuildingPlace |
| Data | none |
| Tests |  |

## What it does

Takes the head of the free list of building records and puts it at the head of the list in use, returning it; when the free head has no next record it is kept and 0 is returned, so at most 999 of the 1,000 records are ever in use (spec G12). The record taken keeps its previous pointer (0, as every free head has).

## How it is used

Called by the start of a building, command 21 (0x429329), and by the automatic placement 0x4294c2; its counterpart is BuildingRecordFree 0x428b39, which puts a record back on the free list.

## Pseudocode

```
ptr record = u32[0x4bf914] free_head                             ; 0x428ad8
if u32[record + 0x10c] == 0     # the head is the last free record: it is kept ; 0x428add-0x428ae4
    return 0                                                     ; 0x428b36
    frame ret                                                    ; 0x428b38
end
record = u32[0x4bf914]                                           ; 0x428ae6
u32[0x4bf914] = u32[record + 0x10c]     # the free list starts at the next record ; 0x428aeb-0x428af1
u32[u32[0x4bf914] + 0x110] = 0     # the new free head has no previous ; 0x428af7-0x428aff
if u32[0x4bf918] used_head != 0                                  ; 0x428b05-0x428b0c
    u32[record + 0x10c] = u32[0x4bf918]     # next = the old head of the list in use ; 0x428b0e-0x428b14
    u32[u32[0x4bf918] + 0x110] = record     # the old head's previous = the record ; 0x428b1a-0x428b26
else
    u32[record + 0x10c] = 0                                      ; 0x428b28-0x428b2a
end
u32[0x4bf918] = record     # the record heads the list in use; its previous pointer stays as the free list left it ; 0x428b30
return record                                                    ; 0x428b35
frame ret     # returns the record in eax                       ; 0x428b35
```
