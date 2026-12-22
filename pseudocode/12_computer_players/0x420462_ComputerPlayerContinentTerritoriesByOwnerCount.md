# 0x420462 ComputerPlayerContinentTerritoriesByOwnerCount
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x420462 |
| Name | ComputerPlayerContinentTerritoriesByOwnerCount |
| Range | 0x420462-0x4204d7 117 sha256:3004059b74883acc85daf0cfd6bd910f31dac844315bd5b6a0a57a61b881fcc2 |
| System | 12 |
| File | 12_computer_players/0x420462_ComputerPlayerContinentTerritoriesByOwnerCount.md |
| Status | written |
| Build order | 0 |
| Tracker | 717 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; viewer:i32@[ebp+8] (the computer player whose view is built, 0 to 6) |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number for the loop end); 0x4f2aec:territory record 1 (the address is used as a number for the loop start); 0x4b8f78:continent records, 32 x 0x14e bytes, continent c at 0x4b8f78 + 0x14e x c (the address is used as a number); territory+0x20:i8 owner (-1 none); territory+0x22:i8 continent number (-1 none); territory+0x66:i8 seen level per player (7 bytes, 0 to 4); territory+0x7e:u8 world cell count (0 = not in use) |
| Writes | 0x4b8f78+0x10:u16 other players' territories on the continent; 0x4b8f78+0x12:u16 the viewer's territories on the continent; 0x4b8f78+0x14:u16 unowned territories on the continent |
| Random | none |
| Calls | none |
| Called by | 0x4206f5 ComputerPlayerTerritoryCountsUpdate |
| Data | none |
| Tests |  |

## What it does

Counts, per continent, the territories in use that the viewer has seen at level 1 or more: the viewer's into continent record + 0x12, unowned ones (owner -1) into + 0x14 and other players' into + 0x10 (16-bit additions onto the counts the reset 0x41fe57 cleared). A territory whose continent number is not 0 to 31 is left out.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x420462-0x420465
i32 viewer = argument 1     # the computer player whose view is being built ; 0x420466
ptr territory = 0x4f2aec     # territory record 1 (territory n at 0x4f241e + 0x6ce x n) ; 0x420469
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count; signed product, lower 32 bits kept; the first test is reached by the jump ; 0x42046e, 0x4204bb-0x4204d0
    if u8[territory + 0x7e] != 0     # world cell count: the territory is in use ; 0x420470-0x420474
        if sx8(i8[territory + 0x66 + viewer]) - 1 >= 0 (signed)     # the viewer has seen it at level 1 or more ; 0x420476-0x42047c
            if sx8(i8[territory + 0x22]) < 0x20 (unsigned)     # continent number 0 to 31 (-1, none, is left out) ; 0x42047e-0x420485
                ptr record = 0x4b8f78 + sx8(i8[territory + 0x22]) * 0x14e     # its continent record ; 0x420487-0x420491
                if sx8(i8[territory + 0x20]) == viewer     # owner   ; 0x420497-0x42049d
                    u16[record + 0x12] = trunc16(u16[record + 0x12] + 1)     # the viewer's territories ; 0x42049f-0x4204a3
                else
                    if sx8(i8[territory + 0x20]) + 1 == 0     # owner -1: unowned ; 0x4204a5-0x4204aa
                        u16[record + 0x14] = trunc16(u16[record + 0x14] + 1)     # unowned territories ; 0x4204ac-0x4204b0
                    else
                        u16[record + 0x10] = trunc16(u16[record + 0x10] + 1)     # other players' territories ; 0x4204b2
                    end
                end
            end
        end
    end
    territory = territory + 0x6ce                                ; 0x4204b6
end
frame pop ebx; pop ebp; ret 4                                    ; 0x4204d2-0x4204d4
```
