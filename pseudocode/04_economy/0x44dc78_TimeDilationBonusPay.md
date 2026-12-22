# 0x44dc78 TimeDilationBonusPay
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44dc78 |
| Name | TimeDilationBonusPay |
| Range | 0x44dc78-0x44dd0e 150 sha256:d873f8dc32eccc0ee3cc6a460aafb62e08d508434c271980b9b750055f24b54c |
| System | 4 |
| File | 04_economy/0x44dc78_TimeDilationBonusPay.md |
| Status | written |
| Build order | 0 |
| Tracker | 1712 |
| Rules | Formulas 16; F23.4 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x4ed50d:u8 player records + 1 player type (0x25e-byte records from 0x4ed50c; 0 = not in the game); 0x49915c:i16 Time Dilation known-by bits (technology 35); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x47fb68:i16 territory count; territory + 0x1d (u8, bit 0 = flags bit 0x100 unused), + 0x20 (i8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x30 (u16 population), + 0x3a + 4 x resource (i32 stock), + 0x7e (u8 cell count); 0x4ed518:i32 player records + 0xc treasury |
| Writes | territory + 0x3a + 4 x resource (i32 stock, resources 1 to 10); 0x4ed518:i32 player records + 0xc treasury (0x25e-byte records from 0x4ed50c) |
| Random | none |
| Calls | none |
| Called by | 0x441fd2 TerritoriesRefreshAtEndOfTurn |
| Data | technologies.csv |
| Tests |  |

## What it does

Pays the Time Dilation bonus (spec Formulas 16, F23.4). For each player slot 0 to 6 that is in the game (player type, record + 1, not 0) and whose bit (1 shifted left by the slot) is in Time Dilation's known-by bits: every territory 1 to the territory count that is in use (cell count + 0x7e not 0), is land (terrain + 0x21 not 0), has colonists (population + 0x30 not 0), is not flagged unused (flags bit 0x100, byte + 0x1d bit 0) and is owned by that slot (+ 0x20) gets 100 added to each stock of resources 1 to 10 (Food to Art; resource 0 is not touched); then the colony's treasury (record + 0xc) gets 500. Stocks and treasury are 32-bit and wrap; no stock limit is applied here.

## How it is used

Its only caller is the territory refresh 0x441fd2 (F23.4), at 0x4420f3, which calls it only when its argument is 0 (not for a loaded save) and the turn number 0x4ed500 is above 1.

## Pseudocode

```
frame push ebx, esi                                              ; 0x44dc78-0x44dc79
i32 slot = 0                                                     ; 0x44dc7a
player_loop: if u8[0x4ed50d + slot * 0x25e] != 0     # player type: in the game ; 0x44dc7c-0x44dc8a
    if (1 << slot) & sx16(i16[0x49915c]) != 0     # Time Dilation known ; 0x44dc8c-0x44dc9e
        i32 number = 1                                           ; 0x44dca0
        go to territory_test                                     ; 0x44dca5
        territory_loop: ptr territory = 0x4f241e + number * 0x6ce ; 0x44dca7-0x44dcad
        if u8[territory + 0x7e] != 0 and u8[territory + 0x21] != 0 and u16[territory + 0x30] != 0 and u8[territory + 0x1d] & 1 == 0 and sx8(i8[territory + 0x20]) == slot     # in use, land, colonists, not unused, owned ; 0x44dcb3-0x44dcd2
            i32 resource = 1                                     ; 0x44dcd4
            add: i32[territory + resource * 4 + 0x3a] = i32[territory + resource * 4 + 0x3a] + 100     # stock, wraps ; 0x44dcd9
            resource = resource + 1                              ; 0x44dcde
            if resource < 11 (signed), go to add                 ; 0x44dcdf-0x44dce2
        end
        number = number + 1                                      ; 0x44dce4
        territory_test: if number <= sx16(i16[0x47fb68]) (signed), go to territory_loop     # territory count ; 0x44dce5-0x44dcee
        i32[0x4ed518 + slot * 0x25e] = i32[0x4ed518 + slot * 0x25e] + 500     # treasury, wraps ; 0x44dcf0-0x44dcf6
    end
end
slot = slot + 1                                                  ; 0x44dd01
if slot < 7 (signed), go to player_loop                          ; 0x44dd02-0x44dd05
frame pop esi, ebx; ret                                          ; 0x44dd0b-0x44dd0d
```
