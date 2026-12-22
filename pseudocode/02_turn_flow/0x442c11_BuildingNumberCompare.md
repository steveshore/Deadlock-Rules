# 0x442c11 BuildingNumberCompare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442c11 |
| Name | BuildingNumberCompare |
| Range | 0x442c11-0x442c3c 43 sha256:c38d514ac010e56b724a41ba9eb38a593f5f179d445b5f728942aa91f6c8e9bb |
| System | 2 |
| File | 02_turn_flow/0x442c11_BuildingNumberCompare.md |
| Status | written |
| Build order | 0 |
| Tracker | 1426 |
| Rules | F27.1 |
| Arguments | cdecl; first_item:ptr@[ebp+8] (address of an i32 building record number in the building order list 0x4dd948); second_item:ptr@[ebp+0xc] (the same for the second building) |
| Returns | i32@eax first building's number minus the second's, -65,535 to 65,535 (below 0: the first building sorts earlier) |
| Reads | 0x521e3e:u16 building records + 0 building number (1,000 records of 0x114 bytes; the address is used as a number); the two i32 items the arguments point to |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr in 0x442c3c |
| Data | none |
| Tests |  |

## What it does

Compare routine of the building order sort: reads the building record number each argument points to and returns the difference of the two buildings' unsigned 16-bit numbers (building record + 0), so the buildings sort lowest number first.

## How it is used

Not a timer or a thread: the building order list routine 0x442c3c pushes its address (0x442c50) as the compare argument of the C runtime sort qsort 0x464ab4, which stores it in 0x57fbb8 (0x464ac6); the sort's inner routines 0x4648d0 and 0x4648a8 call it through that cell (call [0x57fbb8], for example 0x4648f6) while 0x442c3c waits, with two pointers into the list 0x4dd948 (spec F27.1 .183219).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x442c11-0x442c12
ptr first_item = argument 1     # address of an item of the building order list 0x4dd948 ; 0x442c14
ptr first_building = 0x521e3e + i32[first_item] * 0x114     # building record (signed multiply, lower 32 bits kept) ; 0x442c17-0x442c1d
ptr second_item = argument 2                                     ; 0x442c23
ptr second_building = 0x521e3e + i32[second_item] * 0x114       ; 0x442c26-0x442c2c
i32 first_number = zx16(u16[first_building])     # building record + 0: building number ; 0x442c32
i32 second_number = zx16(u16[second_building])                   ; 0x442c35
i32 order = first_number - second_number     # -65,535 to 65,535: below 0 puts the first building earlier ; 0x442c38
return order                                                     ; 0x442c3b
frame pop ebp; ret, returns order in eax                         ; 0x442c3a-0x442c3b
```
