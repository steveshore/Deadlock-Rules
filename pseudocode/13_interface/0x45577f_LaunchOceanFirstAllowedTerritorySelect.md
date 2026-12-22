# 0x45577f LaunchOceanFirstAllowedTerritorySelect
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45577f |
| Name | LaunchOceanFirstAllowedTerritorySelect |
| Range | 0x45577f-0x4557b6 55 sha256:858dd794d342e4e5c2862aa03bf9ea1d38c16d1e89e229e23ae625a4ac97f5ec |
| System | 13 |
| File | 13_interface/0x45577f_LaunchOceanFirstAllowedTerritorySelect.md |
| Status | written |
| Build order | 0 |
| Tracker | 1893 |
| Rules | B15 (.166551) |
| Arguments | cdecl, no arguments read |
| Returns | i32@eax the territory number (+0x1a) of the first offered ocean neighbor, or -1 when none is offered |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); territory + 0x1c (u8 flag byte, bit 0x4 set on every record not offered by 0x4556e8), + 0x1a (i16 territory number) |
| Writes | 0x4af4d4:i32 picked territory of the territory-picker dialogs (the first offered ocean, left as it was when none); territory + 0x1c (u32 flags: bit 0x2 picked set on the territory found) |
| Random | none |
| Calls | none |
| Called by | 0x4557b6 SelectShipLaunchSiteDialogInitialize |
| Data | none |
| Tests |  |

## What it does

Walks the territory records 0 to the territory count and, at the first whose flag bit 0x4 is clear (an ocean neighbor that 0x4556e8 offers in the Select Ship Launch Site dialog), sets its picked bit 0x2, stores its territory number (+0x1a) in the picked territory 0x4af4d4 and returns it; returns -1 when no record is offered, leaving 0x4af4d4 as it was (spec B15 .166551).

## How it is used

Called by the Select Ship Launch Site dialog's initialization 0x4557b6 right after 0x4556e8 marks the offered oceans; the initialization ends the dialog only on a result of 0, so with no offered ocean the dialog still opens (B15).

## Pseudocode

```
i32 record_number = 0                                            ; 0x45577f
ptr territory = 0x4f241e     # territory record 0; records are 0x6ce bytes ; 0x455781
while record_number <= sx16(i16[0x47fb68]) (signed)     # territory count; the code jumps to this test first ; 0x455786, 0x4557a7-0x4557b0
    if (u8[territory + 0x1c] & 4) == 0     # bit 0x4 clear: an offered ocean neighbor ; 0x455788-0x45578c
        u32[territory + 0x1c] = u32[territory + 0x1c] | 2     # bit 0x2: picked ; 0x45578e
        record_number = sx16(i16[territory + 0x1a])     # its territory number ; 0x455792
        i32[0x4af4d4] = record_number     # picked territory of the territory-picker dialogs ; 0x455796
        return sx16(i16[territory + 0x1a])                       ; 0x45579c-0x4557a0
    end
    record_number = record_number + 1                            ; 0x4557a1
    territory = territory + 0x6ce                                ; 0x4557a2
end
return -1     # no record offered; 0x4af4d4 is left as it was    ; 0x4557b2-0x4557b5
```
