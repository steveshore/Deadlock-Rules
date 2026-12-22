# 0x41b864 WarMinisterQueuedUnitsMissingMaterialsRequest
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41b864 |
| Name | WarMinisterQueuedUnitsMissingMaterialsRequest |
| Range | 0x41b864-0x41b903 159 sha256:5b0a1984a349303b36c5236629abf45c3a3846b89380b22a3e42257ae9b7ba37 |
| System | 12 |
| File | 12_computer_players/0x41b864_WarMinisterQueuedUnitsMissingMaterialsRequest.md |
| Status | written |
| Build order | 1 |
| Tracker | 627 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number 0 to 6); minister:ptr@[ebp+0xc] (the War minister's slot record, whose request 16-bit values are + 0x26 + 2 x resource) |
| Returns | none |
| Reads | 0x521e3e-0x56545e building records (1,000 of 0x114 bytes; 0x521e3e the first, 0x56545e the end of the walk); building + 4 (u8 in use), + 8 (i16 territory number), + 0x23 + place (i8 queued unit type of queue place 0 to 3, 0 for none), + 0x28 + 2 x place (i16, below 0 while the place gathers materials), + 0x5c + 0x2c x place + 4 x resource (i32 amount gathered, 11 per place); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x6ce x number, + 0x20); 0x4ed50c:player records of 0x25e bytes (the address is used as a number: the player's record, passed to PriceOfUnitType); minister + 0x28 to + 0x3b (u16 request values of resources 1 to 10) |
| Writes | minister + 0x26 + 2 x resource:u16 request value of resource 1 to 10 (+ 0x28 to + 0x3b), the missing amount added, 16-bit, wraps |
| Random | none |
| Calls | 0x429547 PriceOfUnitType |
| Called by | 0x41b97b WarMinisterScore |
| Data | none |
| Tests |  |

## What it does

Adds to the War minister's material requests what is still missing for every unit queued in the colony: for each building in use whose territory the player owns, for each queue place from 0 up to the first empty one whose 16-bit value + 0x28 is below 0 (still gathering), it prices the unit type (PriceOfUnitType 0x429547) and, for resources 1 to 10 (credits left out), adds the price minus the amount the place has gathered to the request 16-bit value of that resource when the difference is above 0.

## How it is used

The last step of the War minister's score step 0x41b97b, after the building requests 0x41ac65.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x34; push ebx; push esi    # 0x34 bytes of locals: the price buffer ; 0x41b864-0x41b86b
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes ; 0x41b86c
while building < 0x56545e (unsigned)     # 0x56545e is the end of the building records; the jump at 0x41b871 enters the loop at this test ; 0x41b871, 0x41b8ef-0x41b8f5
    if u8[building + 4] != 0     # building in use       ; 0x41b873-0x41b877
        i32 owner = sx8(i8[0x4f243e + sx16(i16[building + 8]) * 0x6ce])     # owner of the building's territory (+ 8), territory records + 0x20 ; 0x41b879-0x41b883
        if owner == argument 1     # player number       ; 0x41b88b-0x41b88e
            i32 place = 0                                        ; 0x41b890
            while u8[building + place + 0x23] != 0     # queued unit type of queue place 0 to 3; an empty place ends the building ; 0x41b892-0x41b897
                if i16[building + place * 2 + 0x28] < 0 (signed)     # this place is still gathering materials ; 0x41b899-0x41b89f
                    PriceOfUnitType 0x429547(argument 1 * 0x25e + 0x4ed50c, sx8(i8[building + place + 0x23]), address of price)     # player record (low 32 bits of the product), unit type, i32 price[13] at [ebp - 0x34] ; 0x41b8a1-0x41b8b9
                    i32 resource = 1                             ; 0x41b8be
                    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs; resources 1 to 10, credits (0) left out ; 0x41b8de-0x41b8e1
                        i32 missing = price[1 + resource] - i32[building + place * 0x2c + resource * 4 + 0x5c]     # i32 at [ebp + resource * 4 - 0x30]: the amount of resource; minus what the place has gathered (11 per place, from + 0x5c) ; 0x41b8c3-0x41b8cd
                        if missing > 0 (signed)                  ; 0x41b8d1-0x41b8d3
                            ptr minister = argument 2     # the War minister's slot record ; 0x41b8d5
                            u16[minister + resource * 2 + 0x26] = trunc16(u16[minister + resource * 2 + 0x26] + trunc16(missing))     # request 16-bit value of resource, 16-bit, wraps ; 0x41b8d8
                        end
                        resource = resource + 1                  ; 0x41b8dd
                    end
                end
                place = place + 1                                ; 0x41b8e3
                if place >= 4 (signed), break                    ; 0x41b8e4-0x41b8e7
            end
        end
    end
    building = building + 0x114                                  ; 0x41b8e9
end
frame pop esi; pop ebx; mov esp, ebp; pop ebp; ret 8             ; 0x41b8fb-0x41b900
```
