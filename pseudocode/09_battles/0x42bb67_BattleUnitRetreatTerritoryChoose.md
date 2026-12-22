# 0x42bb67 BattleUnitRetreatTerritoryChoose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42bb67 |
| Name | BattleUnitRetreatTerritoryChoose |
| Range | 0x42bb67-0x42bcbc 341 sha256:c452d1c3a336ec00221ef1de7d6e6b29e29a5da31747e64c9441e5f29af6b147 |
| System | 9 |
| File | 09_battles/0x42bb67_BattleUnitRetreatTerritoryChoose.md |
| Status | written |
| Build order | 2 |
| Tracker | 970 |
| Rules | F20.4 |
| Arguments | stdcall ret 4; unit:ptr@[ebp+8] (battle unit record joining the battle) |
| Returns | u16@ax the retreat territory's number (territory + 0x1a; the upper 16 bits of eax are 0 then), or -1 in eax when there is none |
| Reads | 0x4d10c4:ptr current battle record, + 0x2 (ptr territory record of the battle); 0x49854b:i8 unit table byte 11 class (24-byte records from 0x498540; 10 fortification, 9 warhead, 3 aircraft); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number); unit + 0x4 (u32 unit type), + 0x18 (u8 side: player number); territory + 0x5c0 (i16 neighbor bits, 7 values, bit b of value w = territory 16 w + b), + 0x20 (i8 owner), + 0x7e (u8 world cell count: not 0 when in use), + 0x1d (u8, bit 0 = flag 0x100 of + 0x1c: unusable), + 0x6d + side (i8 refuel mark of the side), + 0x7a (ptr first invader), + 0x1a (u16 territory number); unit record + 0x54 (ptr next unit) |
| Writes | none |
| Random | none |
| Calls | 0x4240f3 BerserkRaceValueOfBattleUnit; 0x422521 TerritoryHasRoomForUnitType; 0x422ff1 UnitIsOnCovertMission |
| Called by | 0x42bcbc BattleUnitAddFromMapUnit |
| Data | units.csv |
| Tests | T3-0x42bb67-01 |

## What it does

Chooses a battle unit's retreat territory when it joins a battle (spec F20.4 .257846): -1 (none) for Militia (type 22), fortifications (class 10), warheads (class 9) and units under Berserk (0x4240f3); otherwise the first neighbor of the battle territory, in territory-number order, that the unit's side owns, is in use (+0x7e not 0) and usable (+0x1d bit 0 clear), has room for the unit's type (0x422521), for an aircraft has a refuel mark for the side not above the unit type, and has no invader that is not on a covert mission (0x422ff1); -1 when no neighbor qualifies.

## How it is used

Called once by the add-unit routine 0x42bcbc at 0x42be70, which stores ax in battle unit + 0x14 (retreat territory, -1 none).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x42bb67-0x42bb6f
ptr unit = argument 1     # battle unit record joining the battle    ; 0x42bb70
# Militia, fortifications, warheads and units under Berserk get no retreat territory; tested in this order, the first true test stops
if u32[unit + 0x4] == 0x16     # unit type 22, Militia             ; 0x42bb73-0x42bb77
    or sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 0xa     # unit table byte 11 class 10: fortification ; 0x42bb79-0x42bb8d
    or sx8(i8[0x49854b + u32[unit + 0x4] * 24]) == 9     # class 9: warhead (the class is read again) ; 0x42bb8f-0x42bba3
    or BerserkRaceValueOfBattleUnit 0x4240f3(unit) != 0     # Berserk applies ; 0x42bba5-0x42bbaf
    return -1     # no retreat territory                         ; 0x42bbb1-0x42bbb4
end
ptr battle_territory = u32[u32[0x4d10c4] + 0x2]     # current battle record + 0x2: the territory record of the battle ; 0x42bbb9-0x42bbc1
i32 side = zx8(u8[unit + 0x18])     # the unit's side: its player number ; 0x42bbc4-0x42bbcb
i32 word = 0     # 16-bit value of the neighbor bits, 0 to 6                ; 0x42bbce-0x42bbd0
while word < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x42bca6-0x42bcaa
    i16 neighbor_bits = i16[battle_territory + 0x5c0 + word * 2]     # territory + 0x5c0: neighbor bits, bit b of 16-bit value w = territory 16 w + b ; 0x42bbd3-0x42bbd9
    i32 bit = 0                                                  ; 0x42bbe1-0x42bbe3
    while neighbor_bits != 0 and bit < 0x10 (signed)     # tested before each pass ; 0x42bbe6, 0x42bc94-0x42bc9d
        if (neighbor_bits & 1) != 0     # this neighbor bit is set ; 0x42bbeb-0x42bbf0
            ptr territory = 0x4f241e + (word * 16 + bit) * 0x6ce     # territory record of number 16 16-bit value + bit (signed product, lower 32 bits kept) ; 0x42bbf6-0x42bc05
            if sx8(i8[territory + 0x20]) == side     # owned by the unit's colony ; 0x42bc0b-0x42bc12
                and u8[territory + 0x7e] != 0     # in use: it has world cells ; 0x42bc14-0x42bc18
                and (u8[territory + 0x1d] & 1) == 0     # flag 0x100 of territory + 0x1c clear: usable ; 0x42bc1a-0x42bc1e
                and TerritoryHasRoomForUnitType 0x422521(territory, u32[unit + 0x4]) != 0     # room for the unit's type ; 0x42bc20-0x42bc2e
                if sx8(i8[0x49854b + u32[unit + 0x4] * 24]) != 3     # not an aircraft (class 3) ; 0x42bc30-0x42bc44
                    or sx8(i8[territory + 0x6d + side]) <= u32[unit + 0x4] (signed)     # refuel mark of the side (9, 10 or 11) not above the unit type: within refuel reach ; 0x42bc46-0x42bc58
                    i32 open_invader_found = 0                   ; 0x42bc5a-0x42bc5c
                    ptr invader = u32[territory + 0x7a]     # first invader ; 0x42bc5f
                    while invader != 0 and open_invader_found == 0     # tested before each pass ; 0x42bc62, 0x42bc78-0x42bc80
                        if call 0x422ff1(invader) == 0     # covert-mission test: the invader is not on a covert mission (1 to 6) ; 0x42bc64-0x42bc6c
                            open_invader_found = 1               ; 0x42bc6e
                        end
                        invader = u32[invader + 0x54]     # next unit ; 0x42bc75
                    end
                    if open_invader_found == 0                   ; 0x42bc82-0x42bc86
                        return zx16(u16[territory + 0x1a])     # its territory number, in ax; the upper 16 bits of eax are 0 here (eax holds 0 or the 1 from 0x422ff1) ; 0x42bc88-0x42bc8c
                    end
                end
            end
        end
        bit = bit + 1                                            ; 0x42bc8e
        neighbor_bits = trunc16(neighbor_bits >> 1)     # 16-bit sar: signed, rounds toward minus infinity, so bit 15 stays set; the bit count ends the loop ; 0x42bc91
    end
    word = word + 1                                              ; 0x42bca3
end
return -1     # no neighbor qualifies                           ; 0x42bcb0
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 4    ; 0x42bcb3-0x42bcb9
```
