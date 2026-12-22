# 0x41d7f2 ComputerTaskForcePickupOceanTerritoryFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d7f2 |
| Name | ComputerTaskForcePickupOceanTerritoryFind |
| Range | 0x41d7f2-0x41d850 94 sha256:76c9f75fb4e9978320385bb0d6588f6f860309f15aaf44acdac3152bc219adc3 |
| System | 12 |
| File | 12_computer_players/0x41d7f2_ComputerTaskForcePickupOceanTerritoryFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 667 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; region:i32@[ebp+8] (region record number, the land group of territory +0x5d8; records 0x4bb938, 0x6a bytes each); continent:i32@[ebp+0xc] (continent number of the transport's start territory, territory +0x22) |
| Returns | ptr@eax the first ocean territory of that continent among the region's neighbors, in territory number order; 0 when there is none |
| Reads | 0x4bb95a:i16 region records + 0x22 neighbor mask (7 values, bit t = territory t is next to the group or in it; region r at 0x4bb938 + 0x6a x r); 0x4f241e:ptr territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); territory+0x21:u8 terrain (0 ocean); territory+0x22:i8 continent number |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction |
| Data | none |
| Tests |  |

## What it does

Gives the pickup point of a Colonize Cont. or Transport Units task force: the first territory in the region's neighbor mask (region record +0x22, territory number = 16-bit value x 16 + bit) that is ocean and lies on the continent passed (the transport's sea), or 0.

## How it is used

Called by 0x41da1e in state 0 and again when not all members are at the pickup, with the region of the first cargo member on land and the continent of the transport's start territory.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x41d7f2-0x41d7f6
i32 word_index = 0                                               ; 0x41d7f7
while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d843-0x41d846
    i32 bit = 0                                                  ; 0x41d7f9
    i32 bits = sx16(i16[0x4bb95a + argument 1 * 0x35 * 2 + word_index * 2])     # region record + 0x22 neighbor mask 16-bit value (region argument 1 x 0x6a, imul lower 32 bits kept) ; 0x41d7fb-0x41d806
    while bits != 0 and bit < 16 (signed)     # tested before each pass ; 0x41d80a, 0x41d839-0x41d840
        if (bits & 1) != 0                                       ; 0x41d80c-0x41d80e
            ptr territory = 0x4f241e + ((word_index << 4) + bit) * 0x6ce     # territory record 16-bit value x 16 + bit (imul lower 32 bits kept) ; 0x41d810-0x41d81d
            if u8[territory + 0x21] == 0 and sx8(i8[territory + 0x22]) == argument 2     # ocean, on the continent passed ; 0x41d823-0x41d830
                return territory     # jumps to the frame exit   ; 0x41d832-0x41d834
            end
        end
        bit = bit + 1                                            ; 0x41d836
        bits = bits >> 1 (signed, rounds toward minus infinity)     # a sign-extended top bit never shifts out: the bit limit ends that 16-bit value ; 0x41d837
    end
    word_index = word_index + 1                                  ; 0x41d842
end
return 0     # none                                              ; 0x41d848
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x41d84a-0x41d84d
```
