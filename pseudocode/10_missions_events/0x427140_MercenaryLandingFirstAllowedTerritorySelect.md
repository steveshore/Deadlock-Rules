# 0x427140 MercenaryLandingFirstAllowedTerritorySelect
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x427140 |
| Name | MercenaryLandingFirstAllowedTerritorySelect |
| Range | 0x427140-0x427181 65 sha256:68f8ba3cc1b9567a4bfdc58927c306e9fd49c54e9ac9e8ff784292297efc8135 |
| System | 10 |
| File | 10_missions_events/0x427140_MercenaryLandingFirstAllowedTerritorySelect.md |
| Status | written |
| Build order | 0 |
| Tracker | 872 |
| Rules | F14.1 |
| Arguments | cdecl; none |
| Returns | i32@eax the territory number of the first territory where landing is allowed, or -1 when there is none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e+0x1c:u32 territory flags (bit 0x4 barred, territory records of 0x6ce bytes from 0x4f241e); 0x4f241e+0x1a:i16 territory number |
| Writes | 0x4af4d4:i32 chosen landing territory (-1 first, then the territory number found); 0x4f241e+0x1c:u32 territory flags (bit 0x2 set on the territory found) |
| Random | none |
| Calls | none |
| Called by | 0x427181 MercenaryLandingDialogInitialize |
| Data | none |
| Tests |  |

## What it does

Picks the first landing territory for a bought mercenary (spec F14.1, .426029): the chosen territory 0x4af4d4 starts at -1; the territory records from 0 to the count are searched in order for the first whose flag bit 0x4 (barred) is clear, which gets flag bit 0x2 and whose number is stored in 0x4af4d4 and returned. With none, -1 is returned.

## How it is used

Called by the landing dialog set-up 0x427181 right after 0x427018 marks the barred territories; -1 closes the dialog with -1 and nothing is bought. The walk starts at record 0: after a load that record is all zeros (0x437eb6), so for a local colony 0 and a ship mercenary it passes 0x427018's room check and is returned first, number 0 (spec F14.1 .426029).

## Pseudocode

```
u32[0x4af4d4] = 0xffffffff     # chosen landing territory: -1, none yet ; 0x427140
i32 index = 0                                                    ; 0x42714a
ptr territory = 0x4f241e     # territory records, 0x6ce bytes each ; 0x42714c
while index <= sx16(i16[0x47fb68]) (signed)     # territory records 0 to the territory count; the jump at 0x427151 goes to the test first ; 0x427151, 0x427172-0x42717b
{
    if (u8[territory + 0x1c] & 4) == 0     # flag bit 0x4 clear: landing allowed here ; 0x427153-0x427157
    {
        u32[territory + 0x1c] = u32[territory + 0x1c] | 2     # flag bit 0x2: the chosen territory ; 0x427159
        i32 number = sx16(i16[territory + 0x1a])     # territory number ; 0x42715d
        i32[0x4af4d4] = number                                   ; 0x427161
        return sx16(i16[territory + 0x1a])                       ; 0x427167
        frame ret                                                ; 0x42716b
    }
    index = index + 1                                            ; 0x42716c
    territory = territory + 0x6ce                                ; 0x42716d
}
return -1     # no territory allowed                             ; 0x42717d
frame ret                                                        ; 0x427180
```
