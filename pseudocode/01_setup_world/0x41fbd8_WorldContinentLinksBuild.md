# 0x41fbd8 WorldContinentLinksBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41fbd8 |
| Name | WorldContinentLinksBuild |
| Range | 0x41fbd8-0x41fe57 639 sha256:9428ca4d453c0954361e36b00a4965dafe375a433b5c09d74c127729d6b78946 |
| System | 1 |
| File | 01_setup_world/0x41fbd8_WorldContinentLinksBuild.md |
| Status | written |
| Build order | 0 |
| Tracker | 711 |
| Rules | F18.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fb68:i16 territory count; 0x4f2aec:territory record 1, the loop start (the address is used as a number); 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n; the address is used as a number for the loop end and the neighbor records); territory+0x21:i8 terrain (0 ocean, 1 plains, 2 forest, 3 swamp, 4 mountains); territory+0x22:i8 continent number; territory+0x5c0:i16 neighbor bits (7 values, bit b of value w = territory 16 w + b); territory+0x5d0:u32 continents next to the territory; 0x4b8f7a:u16 continent records + 2 land flag (32 records of 0x14e bytes from 0x4b8f78); 0x4b8f80:u32 continent records + 8 continents next to it |
| Writes | 0x4b8f78-0x4bb938:continent records, 32 x 0x14e bytes, all cleared first; 0x4b8f7a:u16 continent records + 2 land flag (1 land, 0 sea); 0x4b8f7c:u16 continent records + 4 terrain kinds (swamp 1, mountains 2, forest 4, plains 8); 0x4b8f80:u32 continent records + 8 continents next to it (bit per continent); 0x4b8f84:u32 continent records + 0xc continents two steps away, not itself; territory+0x5d0:u32 continents next to the territory (bit per continent); territory+0x5d4:u32 continents next to those (land territories only) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x43c170 WorldTerritoryRecordsBuild |
| Data | none |
| Tests |  |

## What it does

Works out the continent links at world creation (F18.2): clears the 32 continent records (0x4b8f78, 334 bytes each), then per territory 1 to the territory count on continent 0 to 31 marks the continent land (+2 = 1, set back to 0 by an ocean territory) and its terrain kinds (+4), and for each neighbor on another continent sets that continent's bit in the territory's +0x5d0 and ORs the territory's +0x5d0 into its continent's +8. Then each land continent with neighbors gets in +0xc the union of its neighbors' +8 without its own bit, and each land territory gets in +0x5d4 the union of +8 over the continents in its +0x5d0, its own continent included (the self test compares with 32, left over from the continent loop).

## How it is used

Called once by the territory records step of world creation 0x43c170, after the continents are numbered (0x41fac4); the masks are read by the computer players (Shipyard sites and the War minister's continent tests, F33).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x41fbd8-0x41fbe0
call 0x45f34c(0x4b8f78, 0, 0x29c0)     # memset (cdecl): the 32 continent records, 334 (0x14e) bytes each, to 0 ; 0x41fbe1-0x41fbf2
# Pass 1: each territory marks its continent's land flag and terrain kinds, and the other continents next to it
ptr territory = 0x4f2aec     # territory record 1           ; 0x41fbf5
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # jumps to this test first; up to the territory count ; 0x41fbfa, 0x41fd17-0x41fd2c
    i32 continent = sx8(i8[territory + 0x22])     # continent number ; 0x41fbff
    if continent >= 0 (signed) and continent < 32 (signed)     # else the territory is skipped ; 0x41fc03-0x41fc0e
        u16[0x4b8f7a + continent * 0x14e] = 1     # continent record + 2: land ; 0x41fc14-0x41fc1a
        i32 terrain = sx8(i8[territory + 0x21])                  ; 0x41fc24
        if terrain <= 4 (unsigned)     # any other value marks nothing ; 0x41fc28-0x41fc2b
            switch terrain     # table 0x41fc34 ; 0x41fc2d
            # table 0x41fc34, 20 bytes (jump)
            case 3: u16[0x4b8f7c + continent * 0x14e] = u16[0x4b8f7c + continent * 0x14e] | 1     # swamp; continent record + 4 terrain kinds ; 0x41fc48-0x41fc4e
                break                                            ; 0x41fc57
            case 4: u16[0x4b8f7c + continent * 0x14e] = u16[0x4b8f7c + continent * 0x14e] | 2     # mountains ; 0x41fc59-0x41fc5f
                break                                            ; 0x41fc68
            case 2: u16[0x4b8f7c + continent * 0x14e] = u16[0x4b8f7c + continent * 0x14e] | 4     # forest ; 0x41fc6a-0x41fc70
                break                                            ; 0x41fc79
            case 1: u16[0x4b8f7c + continent * 0x14e] = u16[0x4b8f7c + continent * 0x14e] | 8     # plains ; 0x41fc7b-0x41fc81
                break                                            ; 0x41fc8a
            case 0: u16[0x4b8f7a + continent * 0x14e] = 0     # ocean; continent record + 2: not land ; 0x41fc8c-0x41fc92
            end
        end
        i32 word_number = 0                                      ; 0x41fc9c
        while word_number < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41fd0c-0x41fd0f
            i16 bits = i16[territory + word_number * 2 + 0x5c0]     # neighbor bits, 16-bit value word_number (bit b = territory 16 x word_number + b) ; 0x41fc9e
            i32 bit_number = 0                                   ; 0x41fca6
            while bits != 0 and bit_number < 16 (signed)     # jumps to this test first ; 0x41fca8, 0x41fd01-0x41fd09
                if (bits & 1) != 0                               ; 0x41fcaa-0x41fcac
                    i32 neighbor_number = word_number * 16 + bit_number     # local_0x4 ; 0x41fcae-0x41fcb5
                    ptr neighbor = 0x4f241e + neighbor_number * 0x6ce     # local_0x8; territory records, 0x6ce bytes each ; 0x41fcb8-0x41fcc8
                    if u8[neighbor + 0x22] != u8[territory + 0x22]     # the neighbor is on another continent ; 0x41fccb-0x41fcd1
                        u32 mask = 1 << (u8[neighbor + 0x22] & 31)     # the shift uses the low 5 bits ; 0x41fcd3-0x41fcde
                        u32[territory + 0x5d0] = u32[territory + 0x5d0] | mask     # continents next to the territory ; 0x41fce0
                        u32[0x4b8f80 + sx8(i8[territory + 0x22]) * 0x14e] = u32[0x4b8f80 + sx8(i8[territory + 0x22]) * 0x14e] | u32[territory + 0x5d0]     # continent record + 8: continents next to it ; 0x41fce6-0x41fcf6
                    end
                end
                bit_number = bit_number + 1                      ; 0x41fcfd
                bits = trunc16(bits >> 1)     # 16-bit, signed, rounds toward minus infinity ; 0x41fcfe
            end
            word_number = word_number + 1                        ; 0x41fd0b
        end
    end
    territory = territory + 0x6ce                                ; 0x41fd11
end
# Pass 2: each land continent notes the continents next to its neighbors, not itself
i32 continent_number = 0                                         ; 0x41fd32
while continent_number < 32 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41fdb7-0x41fdba
    if u16[0x4b8f7a + continent_number * 0x14e] != 0 and u32[0x4b8f80 + continent_number * 0x14e] != 0     # land, with neighbors ; 0x41fd34-0x41fd53
        i32 near_mask = u32[0x4b8f80 + continent_number * 0x14e]     # continent record + 8 ; 0x41fd55-0x41fd5b
        i32 near_number = 0     # local_0xc                      ; 0x41fd62-0x41fd64
        if near_mask != 0                                        ; 0x41fd67-0x41fd69
            while near_mask != 0     # tested at the end of each pass; the first pass always runs ; 0x41fdb2-0x41fdb4
                if (near_mask & 1) != 0                          ; 0x41fd6b-0x41fd71
                    i32 far_mask = u32[0x4b8f80 + near_number * 0x14e]     # record + 8 of the continent next to it ; 0x41fd73-0x41fd7a
                    i32 far_number = 0                           ; 0x41fd81
                    if far_mask != 0                             ; 0x41fd83-0x41fd85
                        while far_mask != 0     # tested at the end of each pass; the first pass always runs ; 0x41fda9-0x41fdab
                            if (far_mask & 1) != 0 and continent_number != far_number     ; 0x41fd87-0x41fd8e
                                u32[0x4b8f84 + continent_number * 0x14e] = u32[0x4b8f84 + continent_number * 0x14e] | (1 << (far_number & 31))     # continent record + 0xc: two steps away ; 0x41fd90-0x41fd9f
                            end
                            far_mask = far_mask >> 1     # signed, rounds toward minus infinity ; 0x41fda6
                            far_number = far_number + 1          ; 0x41fda8
                        end
                    end
                end
                near_mask = near_mask >> 1     # signed, rounds toward minus infinity ; 0x41fdad
                near_number = near_number + 1                    ; 0x41fdaf
            end
        end
    end
    continent_number = continent_number + 1                      ; 0x41fdb6
end
# Pass 3: each land territory notes the continents next to the continents next to it
territory = 0x4f2aec     # territory record 1                    ; 0x41fdc0
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # jumps to this test first ; 0x41fdc5, 0x41fe35-0x41fe4a
    if u8[territory + 0x21] != 0 and u32[territory + 0x5d0] != 0     # land, next to another continent ; 0x41fdc7-0x41fdd4
        i32 near_mask = u32[territory + 0x5d0]     # local_0x10  ; 0x41fdd6-0x41fddc
        i32 near_number = 0     # local_0x14                     ; 0x41fddf-0x41fde1
        if near_mask != 0                                        ; 0x41fde4-0x41fde8
            while near_mask != 0     # tested at the end of each pass; the first pass always runs ; 0x41fe29-0x41fe2d
                if (u8 near_mask & 1) != 0                       ; 0x41fdea-0x41fdee
                    i32 far_mask = u32[0x4b8f80 + near_number * 0x14e]     # continent record + 8 ; 0x41fdf0-0x41fdf7
                    i32 far_number = 0                           ; 0x41fdfe
                    if far_mask != 0                             ; 0x41fe00-0x41fe02
                        while far_mask != 0     # tested at the end of each pass; the first pass always runs ; 0x41fe1f-0x41fe21
                            if (far_mask & 1) != 0 and continent_number != far_number     # continent_number is always 32 here (left from pass 2), so nothing is left out ; 0x41fe04-0x41fe0b
                                u32[territory + 0x5d4] = u32[territory + 0x5d4] | (1 << (far_number & 31))     # continents across its neighbors ; 0x41fe0d-0x41fe16
                            end
                            far_mask = far_mask >> 1     # signed, rounds toward minus infinity ; 0x41fe1c
                            far_number = far_number + 1          ; 0x41fe1e
                        end
                    end
                end
                near_mask = near_mask >> 1     # signed, rounds toward minus infinity (in memory) ; 0x41fe23
                near_number = near_number + 1                    ; 0x41fe26
            end
        end
    end
    territory = territory + 0x6ce                                ; 0x41fe2f
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     ; 0x41fe50-0x41fe56
```
