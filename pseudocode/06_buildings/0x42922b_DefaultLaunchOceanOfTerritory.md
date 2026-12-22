# 0x42922b DefaultLaunchOceanOfTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42922b |
| Name | DefaultLaunchOceanOfTerritory |
| Range | 0x42922b-0x429329 254 sha256:fa09472f2d96351f1712903e98de43e4516711affc2d0295214686a9a1864013 |
| System | 6 |
| File | 06_buildings/0x42922b_DefaultLaunchOceanOfTerritory.md |
| Status | written |
| Build order | 2 |
| Tracker | 927 |
| Rules | B15 (.166551) |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record of the new Shipyard or Hydroport) |
| Returns | i32@eax the territory number of the default launch ocean, or 0 when there is no ocean neighbor |
| Reads | territory+0x5c0:i16 neighbor bits (7 values, territories 0 to 111); territory+0x20:u8 owner; 0x4f241e-0x521e3e territory records (112 of 0x6ce bytes): + 0x1a (i16 number), + 0x1d (u8 flags, bit 0x1 unusable), + 0x20 (u8 owner), + 0x21 (u8 terrain, 0 ocean), + 0x7e (u8 in use) |
| Writes | none |
| Random | none |
| Calls | 0x422521 TerritoryHasRoomForUnitType |
| Called by | 0x429329 BuildingStart |
| Data | none |
| Tests |  |

## What it does

Picks the default launch ocean of a Shipyard or Hydroport (B15): over the territory's neighbors in number order that are ocean, in use and not unusable, the first one with the same owner and room for a Sea Transport (0x422521 with unit type 12) is taken at once; otherwise the one with the strictly highest score, 1 while no candidate is held + 2 unowned + 4 same owner + 8 room for a Sea Transport, so the first wins a tie; with none, 0.

## How it is used

Called by the start of a building 0x429329 (at 0x429436) for family 7; the result goes into building + 0x10. The owner compared is the territory's owner byte, not a player argument.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x10; push ebx; push esi; push edi ; 0x42922b-0x429233
ptr best = 0     # best ocean neighbor so far (territory record) ; 0x429234-0x429236
i32 best_score = 0                                               ; 0x429239-0x42923b
i32 word = 0                                                     ; 0x42923e-0x429240
while word < 7 (signed)     # test at the loop end            ; 0x429305-0x429309
    ptr territory = argument 1     # territory of the Shipyard or Hydroport ; 0x429243
    i16 bits = i16[territory + 0x5c0 + word * 2]     # neighbor bits of territories 16 x 16-bit value to 16 x 16-bit value + 15 ; 0x429246-0x429249
    i32 bit = 0                                                  ; 0x429251
    while bits != 0 and bit < 16 (signed)     # tested first, through a jump ; 0x429253, 0x4292f4-0x4292fc
        if bits & 1 != 0                                         ; 0x429258-0x42925d
            ptr neighbor = 0x4f241e + (word * 16 + bit) * 0x6ce     # territory record; signed multiply, lower 32 bits kept ; 0x429263-0x429271
            // ocean (terrain + 0x21 == 0), not an unusable slot (+ 0x1d bit 0x1 clear), in use (+ 0x7e set)
            if u8[neighbor + 0x21] == 0 and u8[neighbor + 0x1d] & 1 == 0 and u8[neighbor + 0x7e] != 0 ; 0x429277-0x429287
                // the room check is made only when the owners match
                if u8[territory + 0x20] == u8[neighbor + 0x20] and call 0x422521(neighbor, 12) != 0     # room for a Sea Transport (unit type 12) ; 0x429289-0x42929e
                    return sx16(i16[neighbor + 0x1a])     # its territory number; jumps to the frame exit ; 0x4292a0-0x4292a4
                end
                i32 score = 0                                    ; 0x4292a6-0x4292a8
                if best == 0, score = score | 1     # no candidate yet ; 0x4292ab-0x4292b1
                if sx8(i8[neighbor + 0x20]) == -1, score = score | 2     # unowned (owner + 1 == 0) ; 0x4292b5-0x4292bc
                if u8[argument 1 + 0x20] == u8[neighbor + 0x20], score = score | 4     # same owner as the territory ; 0x4292c0-0x4292cb
                if call 0x422521(neighbor, 12) != 0, score = score | 8     # room for a Sea Transport ; 0x4292cf-0x4292db
                if score > best_score (signed)     # strictly higher: the first wins a tie ; 0x4292df-0x4292e5
                    best = neighbor                             ; 0x4292e7
                    best_score = score                           ; 0x4292ea-0x4292ed
                end
            end
        end
        bit = bit + 1                                            ; 0x4292f0
        bits = trunc16(bits >> 1)     # 16-bit, signed, rounds toward minus infinity: a set bit 15 stays set, so the loop then ends only at bit 16 ; 0x4292f1
    end
    word = word + 1                                              ; 0x429302
end
if best != 0, return sx16(i16[best + 0x1a])     # its territory number ; 0x42930f-0x42931c
return 0     # no ocean neighbor                               ; 0x42931e
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x429320-0x429326
```
