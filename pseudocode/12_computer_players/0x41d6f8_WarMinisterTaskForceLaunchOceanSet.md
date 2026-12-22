# 0x41d6f8 WarMinisterTaskForceLaunchOceanSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d6f8 |
| Name | WarMinisterTaskForceLaunchOceanSet |
| Range | 0x41d6f8-0x41d7f2 250 sha256:08a53cccff743c4f4952937d753b1506f19033bdf30756fe294cc96ecf8a3aac |
| System | 12 |
| File | 12_computer_players/0x41d6f8_WarMinisterTaskForceLaunchOceanSet.md |
| Status | written |
| Build order | 24 |
| Tracker | 666 |
| Rules | F33.15 + B15 |
| Arguments | stdcall ret 0xc; player_number:i32@[ebp+8]; territory:ptr@[ebp+0xc] (territory record of the Shipyard); building:ptr@[ebp+0x10] (the Shipyard's building record) |
| Returns | none (eax as left) |
| Reads | 0x4b6928:i16 task-force records + 0x24 member slot 0 value (0x4b6904 + 0x420 x player + 0x84 x task force, 8 per player); 0x4b6918:i32 task-force records + 0x14 target continent; 0x4b8f80:u32 continent records + 8 continents next to it, bit per continent (continent c at 0x4b8f78 + 0x14e x c); territory + 0x5c0 (i16 x 7 neighbor bits, bit b of value w = territory 16 w + b); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number): territory + 0x1a (i16 territory number), + 0x21 (u8 terrain, 0 ocean), + 0x22 (i8 continent number) |
| Writes | building + 0x10 (u16 launch ocean territory number); through SendBuildingSettings 0x445d30: command 26 and the building's settings |
| Random | none |
| Calls | 0x445d30 SendBuildingSettings |
| Called by | 0x41a430 WarMinisterUnitsQueueInBuildings |
| Data | none |
| Tests |  |

## What it does

Sets a Shipyard's launch ocean for the War minister's ship-waiting task forces (spec F33.15 .318809): for task forces 0 to 7 whose member slot 0 wants a Sea Transport (-4) or a warship (-5), the first ocean neighbor of the Shipyard's territory, in territory order, whose continent is next to the task force's target continent becomes the launch ocean and is sent with command 26; it stops after the first one set.

## How it is used

Called by the War minister's unit orders 0x41a430 for a Shipyard (0x41a87a), before its queued transports and warships come off the needs.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x41d6f8-0x41d700
i32 force = 0     # task-force index 0 to 7 (local_0x4)         ; 0x41d701-0x41d703
while force < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d7df-0x41d7e3
    # task force record = 0x4b6904 + argument 1 * 0x420 + force * 0x84 (the index scaled as (force << 5) + force values of 4 bytes; argument 1 * 0x84 signed, lower 32 bits kept, then x 8)
    if i16[0x4b6928 + argument 1 * 0x420 + force * 0x84] == -4 or i16[0x4b6928 + argument 1 * 0x420 + force * 0x84] == -5     # member slot 0 (task force + 0x24) wants a Sea Transport (class 4) or a warship (class 5) ; 0x41d706-0x41d742
        i32 target_continent = i32[0x4b6918 + argument 1 * 0x420 + force * 0x84]     # task force + 0x14 target continent ; 0x41d748-0x41d760
        u32 continents_next_to = u32[0x4b8f80 + target_continent * 0x14e]     # continent record + 8: bit per continent next to it; index x 0xa7 signed, lower 32 bits kept, then x 2 (local_0x8) ; 0x41d763-0x41d770
        i32 word_index = 0     # neighbor 16-bit value 0 to 6 (esi)    ; 0x41d773
        while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d7d6-0x41d7da
            i16 bits = i16[argument 2 + 0x5c0 + word_index * 2]     # the territory's neighbor bits, bit b of 16-bit value w = territory 16 w + b (ax) ; 0x41d775-0x41d778
            i32 bit_index = 0     # edx                              ; 0x41d780
            while bits != 0 and bit_index < 16 (signed)     # the first test is reached by the jump at 0x41d782 ; 0x41d782, 0x41d7cc-0x41d7d4
                if (bits & 1) != 0     # territory 16 x word_index + bit_index is a neighbor ; 0x41d784-0x41d786
                    ptr ocean = 0x4f241e + (word_index * 16 + bit_index) * 0x6ce     # its territory record; product signed, lower 32 bits kept (ebx) ; 0x41d788-0x41d795
                    if u8[ocean + 0x21] == 0     # terrain 0: ocean ; 0x41d79b-0x41d79f
                        if (continents_next_to & (1 << (u8[ocean + 0x22] & 31))) != 0     # its continent is next to the target continent; the shift count is taken mod 32 ; 0x41d7a1-0x41d7ae
                            u16[argument 3 + 0x10] = u16[ocean + 0x1a]     # the building's launch ocean = the ocean's territory number ; 0x41d7b0-0x41d7b7
                            SendBuildingSettings 0x445d30(argument 2, argument 3)     # command 26 ; 0x41d7bb-0x41d7c1
                            go to done     # only the first ocean found is used ; 0x41d7c6
                        end
                    end
                end
                bit_index = bit_index + 1                        ; 0x41d7c8
                bits = bits >> 1     # sar: signed, the top bit is copied down; the count of 16 ends the loop when bit 15 is set ; 0x41d7c9
            end
            word_index = word_index + 1                          ; 0x41d7d6
        end
    end
    force = force + 1                                            ; 0x41d7dc
end
done: frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc     # returns no value (eax as left) ; 0x41d7e9-0x41d7ef
```
