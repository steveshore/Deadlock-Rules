# 0x41df7a ComputerTaskForceExpandTargetFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41df7a |
| Name | ComputerTaskForceExpandTargetFind |
| Range | 0x41df7a-0x41e049 207 sha256:d60d00683a58ff9d8bb1f202d1861a085a3750b1de9642d34f23c1affd441134 |
| System | 12 |
| File | 12_computer_players/0x41df7a_ComputerTaskForceExpandTargetFind.md |
| Status | written |
| Build order | 4 |
| Tracker | 677 |
| Rules | F33.8 |
| Arguments | stdcall ret 0xc; region:i32@[ebp+8] (region number 0 to 31: a connected group of a colony's land territories); purpose:i32@[ebp+0xc] (Expand purpose 0 to 5); value_to_beat:i32@[ebp+0x10] (the value a target must exceed) |
| Returns | ptr@eax the chosen territory record, or 0 when no candidate's value exceeds value_to_beat |
| Reads | 0x4bb938:region records, 32 x 0x6a bytes (the address is used as a number): region + 0x22 (7 u16 neighbor bit mask, bit b of value w = territory 16 w + b); 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number): territory + 0x20 (i8 owner, -1 none), + 0x648 (u32 enemy presence, 0 none) |
| Writes | none |
| Random | none |
| Calls | 0x41dedd ComputerTaskForceExpandTerritoryValue |
| Called by | 0x41bc04 ComputerTaskForceExpandForPurposeRequest; 0x41e049 ComputerTaskForceExpandNewTargetFind |
| Data | none |
| Tests |  |

## What it does

Searches the territories in the region's neighbor mask (region + 0x22) for an Expand target (spec F33.8 .301634): among the unowned ones it takes the one whose value (0x41dedd) is highest and above value_to_beat, the first on a tie, in mask order. Territories with + 0x648 = 0 win over the others: at the first one the search starts again (best value back to value_to_beat, no target), and from then on any territory with + 0x648 not 0 is skipped.

## How it is used

0x41bc04 searches the region of the colony's home territory for a new Expand task force; 0x41e049 searches the region of the task force's first member when its target is gone or taken.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x14; push ebx; push esi; push edi ; 0x41df7a-0x41df82
i32 best_value = argument 3     # the value to beat (the current site's value) ; 0x41df83-0x41df86
i32 found_clear = 0     # 1 once a candidate with no enemy units (+0x648 = 0) was seen ; 0x41df89-0x41df8b
ptr region = 0x4bb938 + argument 1 * 0x6a     # region record (connected group of a colony's land territories); product signed, lower 32 bits kept ; 0x41df8e-0x41df98
ptr target = 0                                               ; 0x41df9b-0x41df9d
i32 word_index = 0                                           ; 0x41dfa0-0x41dfa2
while word_index < 7 (signed)     # the 7 16-bit values of the neighbor bit mask; tested at the end of each pass; the first pass always runs ; 0x41e033-0x41e037
    i16 bits = i16[region + 0x22 + word_index * 2]     # neighbor bit mask: territories bordering the group (its own territories included) ; 0x41dfa5-0x41dfab
    i32 bit = 0                                              ; 0x41dfb0
    while bits != 0 and bit < 0x10 (signed)     # tested before each pass (the jump at 0x41dfb2 goes to the test) ; 0x41dfb2, 0x41e026-0x41e02e
        if (bits & 1) != 0                                   ; 0x41dfb4-0x41dfb9
            ptr territory = 0x4f241e + (word_index * 16 + bit) * 0x6ce     # territory record; shift wraps, product signed, lower 32 bits kept ; 0x41dfbb-0x41dfc9
            if sx8(i8[territory + 0x20]) + 1 == 0     # owner -1: unowned (land is not tested) ; 0x41dfcf-0x41dfd4
                if found_clear == 0 or u32[territory + 0x648] == 0     # once a territory with no enemy units was seen, the others are skipped ; 0x41dfd6-0x41dfe3
                    if u32[territory + 0x648] == 0 and found_clear == 0     # the first territory with no enemy units: the search starts again among such territories ; 0x41dfe5-0x41dff2
                        found_clear = 1                      ; 0x41dff4
                        best_value = argument 3              ; 0x41dffb-0x41dffe
                        target = 0     # then straight on to the valuation ; 0x41e001-0x41e006
                    end
                    # with +0x648 = 0 the code jumps straight to the valuation (0x41dfec, 0x41dff2, 0x41e006); only with +0x648 not 0 does it test found_clear again, which is then always 0 (0x41dfd6)
                    if u32[territory + 0x648] == 0 or found_clear == 0     # always so here ; 0x41e008-0x41e00c
                        i32 value = ComputerTaskForceExpandTerritoryValue 0x41dedd(territory, argument 2)     # argument 2: Expand purpose 0 to 5 ; 0x41e00e-0x41e012
                        if value > best_value (signed)       ; 0x41e017-0x41e01a
                            target = territory               ; 0x41e01c
                            best_value = value               ; 0x41e01f
                        end
                    end
                end
            end
        end
        bit = bit + 1                                        ; 0x41e022
        bits = trunc16(bits >> 1)     # 16-bit shift, signed, rounds toward minus infinity: with bit 15 set it never reaches 0 and only bit < 16 ends the loop ; 0x41e023
    end
    word_index = word_index + 1                              ; 0x41e030
end
return target     # territory record, or 0 when none beats argument 3 ; 0x41e03d
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc ; 0x41e040-0x41e046
```
