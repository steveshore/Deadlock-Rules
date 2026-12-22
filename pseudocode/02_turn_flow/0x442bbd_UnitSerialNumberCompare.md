# 0x442bbd UnitSerialNumberCompare
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442bbd |
| Name | UnitSerialNumberCompare |
| Range | 0x442bbd-0x442be2 37 sha256:3e4b67739fd38b558140f71bd0bcbfa5e57c2d70eda016bd82115053bf52ded1 |
| System | 2 |
| File | 02_turn_flow/0x442bbd_UnitSerialNumberCompare.md |
| Status | written |
| Build order | 0 |
| Tracker | 1424 |
| Rules | F27.1 |
| Arguments | cdecl; first_item:ptr@[ebp+8] (address of an i32 unit record number in the unit order list 0x4de8e8); second_item:ptr@[ebp+0xc] (the same for the second unit) |
| Returns | i32@eax first unit's serial number minus the second's, -65,535 to 65,535 (below 0: the first unit sorts earlier) |
| Reads | 0x56545e:u16 unit records + 0 serial number (560 records of 0x5c bytes; the address is used as a number); the two i32 items the arguments point to |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr in 0x442be2 |
| Data | none |
| Tests |  |

## What it does

Compare routine of the unit order sort: reads the unit record number each argument points to and returns the difference of the two units' unsigned 16-bit serial numbers (unit record + 0), so the units sort lowest serial number first.

## How it is used

Not a timer or a thread: the unit order list routine 0x442be2 pushes its address (0x442bf6) as the compare argument of the C runtime sort qsort 0x464ab4, which stores it in 0x57fbb8 (0x464ac6); the sort's inner routines 0x4648d0 and 0x4648a8 call it through that cell (call [0x57fbb8], for example 0x4648f6) while 0x442be2 waits, with two pointers into the list 0x4de8e8 (spec F27.1 .183219).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x442bbd-0x442bbe
ptr first_item = argument 1     # address of an item of the unit order list 0x4de8e8 ; 0x442bc0
ptr first_unit = 0x56545e + i32[first_item] * 0x5c     # unit record (signed multiply, lower 32 bits kept) ; 0x442bc3-0x442bc6
ptr second_item = argument 2                                     ; 0x442bcc
ptr second_unit = 0x56545e + i32[second_item] * 0x5c            ; 0x442bcf-0x442bd2
i32 first_serial = zx16(u16[first_unit])     # unit record + 0: serial number ; 0x442bd8
i32 second_serial = zx16(u16[second_unit])                       ; 0x442bdb
i32 order = first_serial - second_serial     # -65,535 to 65,535: below 0 puts the first unit earlier ; 0x442bde
return order                                                     ; 0x442be1
frame pop ebp; ret, returns order in eax                         ; 0x442be0-0x442be1
```
