# 0x45e154 SetTaxRatesDialogNextTerritoryFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45e154 |
| Name | SetTaxRatesDialogNextTerritoryFind |
| Range | 0x45e154-0x45e1b0 92 sha256:571678235379232d98146edcdcc2827b6de99d3be0fa20a5edba826116126cc5 |
| System | 13 |
| File | 13_interface/0x45e154_SetTaxRatesDialogNextTerritoryFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 2045 |
| Rules | F37.9 |
| Arguments | cdecl, none |
| Returns | i32@eax the number of the next territory (1 to the territory count) that is land and owned by the local player, or -1 when there is none |
| Reads | 0x57f644:ptr Set Tax Rates shown territory record (0 when the shown territory is not the local colony's) and its + 0x1a (i16 territory number); 0x47fb68:i16 territory count; 0x4dd920:u32 local player; 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x6ce x number, + 0x20); 0x4f243f:u8 territory terrain (+ 0x21, 0 ocean) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x45e517 SetTaxRatesDialogCommand |
| Data | none |
| Tests |  |

## What it does

Steps up from the shown territory's number (from 1 when 0x57f644 is 0), wrapping after the territory count to 1, and gives the first territory owned by the local player whose terrain is not ocean; the start territory itself is tested last, and -1 means none.

## How it is used

Called by the Set Tax Rates commands 0x45e517 for Next (21); a result other than -1 is shown with 0x45e30e and the readouts 0x45e209.

## Pseudocode

```
# Territory records: 0x4f241e + 0x6ce x number; + 0x20 owner (0x4f243e), + 0x21 terrain (0x4f243f, 0 ocean)
if u32[0x57f644] != 0     # shown territory record (0 when the shown territory is not the local colony's) ; 0x45e154-0x45e15b
{
    i32 start = sx16(i16[u32[0x57f644] + 0x1a])     # its territory number ; 0x45e15d-0x45e162
    i32 number = start                                           ; 0x45e166
    go on after the else     # jmp ; 0x45e168
}
else
{
    start = 1                                                    ; 0x45e16a
    number = start                                               ; 0x45e16f
}
while start != number     # tested at the end of each pass; the first pass always runs; the start territory is tested last ; 0x45e1a8-0x45e1aa
{
    number = number + 1                                              ; 0x45e171
    if number > sx16(i16[0x47fb68]) (signed), number = 1     # past the territory count: wrap to territory 1 ; 0x45e172-0x45e17d
    if sx8(i8[0x4f243e + number * 0x6ce]) == u32[0x4dd920]     # owner is the local player ; 0x45e182-0x45e196
    {
        if u8[0x4f243f + number * 0x6ce] != 0, return number     # land: found (eax holds number at the ret) ; 0x45e198-0x45e1a6
    }
}
number = -1     # none found ; 0x45e1ac
return number                                                    ; 0x45e1af
frame ret     # returns number in eax ; 0x45e1af
```
