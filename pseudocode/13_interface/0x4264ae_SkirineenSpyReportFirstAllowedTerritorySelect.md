# 0x4264ae SkirineenSpyReportFirstAllowedTerritorySelect
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4264ae |
| Name | SkirineenSpyReportFirstAllowedTerritorySelect |
| Range | 0x4264ae-0x4264ef 65 sha256:68f8ba3cc1b9567a4bfdc58927c306e9fd49c54e9ac9e8ff784292297efc8135 |
| System | 13 |
| File | 13_interface/0x4264ae_SkirineenSpyReportFirstAllowedTerritorySelect.md |
| Status | written |
| Build order | 0 |
| Tracker | 854 |
| Rules |  |
| Arguments | cdecl; none |
| Returns | i32@eax the number of the first territory that is not barred, or -1 when every territory is barred |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); territory +0x1a:i16 number; territory +0x1c:u32 flags (bit 0x4 barred) |
| Writes | 0x4af4d4:i32 picked territory of the territory-picker dialogs (-1 first, then the number found); territory +0x1c:u32 flags (bit 0x2 picked, set on the territory found) |
| Random | none |
| Calls | none |
| Called by | 0x4264ef SkirineenInformationPurchaseDialogInitialize |
| Data | none |
| Tests |  |

## What it does

Picks the first territory offered by the Skirineen spy report picker: it sets the pick 0x4af4d4 to -1, searches the territory records from 0 to the territory count for the first one that is not barred, marks it picked and stores and returns its number; it returns -1 when all are barred.

## How it is used

The same code as MercenaryLandingFirstAllowedTerritorySelect 0x427140.

## Pseudocode

```
i32[0x4af4d4] picked_territory = -1                          ; 0x4264ae
i32 territory_number = 0                                     ; 0x4264b8
ptr territory = 0x4f241e     # territory record 0, 0x6ce bytes each ; 0x4264ba
while territory_number <= sx16(i16[0x47fb68] territory_count) (signed)     # tested before each pass; the jump at 0x4264bf enters the loop at this test ; 0x4264bf, 0x4264e0-0x4264e9
    if (u8[territory + 0x1c] & 4) == 0     # flag bit 0x4: barred from the pick ; 0x4264c1-0x4264c5
        u32[territory + 0x1c] = u32[territory + 0x1c] | 2     # flag bit 0x2: picked ; 0x4264c7
        i32[0x4af4d4] picked_territory = sx16(i16[territory + 0x1a])     # territory number ; 0x4264cb-0x4264cf
        return sx16(i16[territory + 0x1a])                   ; 0x4264d5
        frame ret     # returns here                         ; 0x4264d9
    end
    territory_number = territory_number + 1                  ; 0x4264da
    territory = territory + 0x6ce                            ; 0x4264db
end
return -1                                                    ; 0x4264eb
frame ret                                                    ; 0x4264ee
```
