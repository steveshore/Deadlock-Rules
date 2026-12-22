# 0x42240c SeaTransportFreeCargoSlotFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42240c |
| Name | SeaTransportFreeCargoSlotFind |
| Range | 0x42240c-0x42243d 49 sha256:71633a0eb2ddceaafd7ad9022b5c1eacb0c80a82e2e06cb30de7ead783f17db9 |
| System | 8 |
| File | 08_units_movement/0x42240c_SeaTransportFreeCargoSlotFind.md |
| Status | written |
| Build order | 2 |
| Tracker | 763 |
| Rules | F12.2; U2 |
| Arguments | stdcall ret 4; transport:ptr@[ebp+8] (unit record, expected to be a Sea Transport) |
| Returns | i32@eax the first free cargo slot 0 to 2, or -1 when all 3 are taken or the unit is not a Sea Transport |
| Reads | 0x477c85:text DEBUG.TXT line 'Trying to load unit onto non-transport.'; transport + 6 (i8 type, 12 Sea Transport), + 0x48 (3 x ptr cargo slots) |
| Writes | DEBUG.TXT through 0x430287 |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite |
| Called by | 0x42243d UnitBoardSeaTransport |
| Data | units.csv |
| Tests |  |

## What it does

Gives the number (0 to 2) of the first empty cargo slot (+0x48, +0x4c, +0x50) of a Sea Transport (unit type 12), or -1 when all three are taken (spec F12.2, U2). For a unit of any other type it writes the DEBUG.TXT line 'Trying to load unit onto non-transport.' (0x430287) and gives -1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x42240c-0x42240d
ptr transport = argument 1                                       ; 0x42240f
if sx8(i8[transport + 6]) type == 12     # Sea Transport          ; 0x422412-0x422419
    i32 slot = 0                                                 ; 0x42241b
    while slot < 3 (signed)     # tested at the end of each pass, the first pass always runs ; 0x422425-0x422428
        if u32[transport + 0x48 + slot * 4] cargo == 0, return slot     # first free cargo slot, 0 to 2 ; 0x42241d-0x422422
        slot = slot + 1                                          ; 0x422424
    end
    go to no_slot     # all 3 slots are taken                    ; 0x42242a
else
    DebugLogMessageWrite 0x430287(0x477c85 "Trying to load unit onto non-transport.")     # DEBUG.TXT line ; 0x42242c-0x422431
end
no_slot: return -1     # or eax, 0xffffffff                      ; 0x422436
frame pop ebp; ret 4                                             ; 0x422439-0x42243a
```
