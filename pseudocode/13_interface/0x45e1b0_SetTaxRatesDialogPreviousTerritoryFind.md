# 0x45e1b0 SetTaxRatesDialogPreviousTerritoryFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e1b0 |
| Name | SetTaxRatesDialogPreviousTerritoryFind |
| Range | 0x45e1b0-0x45e209 89 sha256:7048154e3073ba58258c4c902861ac5d397d5d5adac6c5b876b9ac315d19a15c |
| System | 13 |
| File | 13_interface/0x45e1b0_SetTaxRatesDialogPreviousTerritoryFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 2046 |
| Rules | F37.9 |
| Arguments | cdecl, none |
| Returns | i32@eax the number of the previous territory (1 to the territory count) that is land and owned by the local player, or -1 when there is none |
| Reads | 0x57f644:ptr Set Tax Rates shown territory record (0 when the shown territory is not the local colony's) and its + 0x1a (i16 territory number); 0x47fb68:i16 territory count; 0x4dd920:u32 local player; 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x6ce x number, + 0x20); 0x4f243f:u8 territory terrain (+ 0x21, 0 ocean) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x45e517 SetTaxRatesDialogCommand |
| Data | none |
| Tests |  |

## What it does

Steps down from the shown territory's number (from the territory count when 0x57f644 is 0), wrapping below 1 to the territory count, and gives the first territory owned by the local player whose terrain is not ocean; the start territory itself is tested last, and -1 means none.

## How it is used

Called by the Set Tax Rates commands 0x45e517 for Prev. (20); a result other than -1 is shown with 0x45e30e and the readouts 0x45e209.

## Pseudocode

```
# Territory records: 0x4f241e + 0x6ce x number; + 0x20 owner (0x4f243e), + 0x21 terrain (0x4f243f, 0 ocean)
if u32[0x57f644] != 0     # shown territory record (0 when the shown territory is not the local colony's) ; 0x45e1b0-0x45e1b7
{
    i32 start = sx16(i16[u32[0x57f644] + 0x1a])     # its territory number ; 0x45e1b9-0x45e1be
    i32 number = start                                           ; 0x45e1c2
    go on after the else     # jmp ; 0x45e1c4
}
else
{
    start = sx16(i16[0x47fb68])     # territory count ; 0x45e1c6
    number = start                                               ; 0x45e1cd
}
while start != number     # tested at the end of each pass; the first pass always runs; the start territory is tested last ; 0x45e201-0x45e203
{
    number = number - 1                                              ; 0x45e1cf
    if number <= 0 (signed), number = sx16(i16[0x47fb68])     # below territory 1: wrap to the last territory ; 0x45e1d0-0x45e1d4
    if sx8(i8[0x4f243e + number * 0x6ce]) == u32[0x4dd920]     # owner is the local player ; 0x45e1db-0x45e1ef
    {
        if u8[0x4f243f + number * 0x6ce] != 0, return number     # land: found (eax holds number at the ret) ; 0x45e1f1-0x45e1ff
    }
}
number = -1     # none found ; 0x45e205
return number                                                    ; 0x45e208
frame ret     # returns number in eax ; 0x45e208
```
