# 0x41d8c3 ComputerTaskForceTerritoryBordersTerritoryCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d8c3 |
| Name | ComputerTaskForceTerritoryBordersTerritoryCheck |
| Range | 0x41d8c3-0x41d926 99 sha256:894b650b1c71759e1b856df687239db21ccf7279bed7b16c2ceb7a802164a02b |
| System | 12 |
| File | 12_computer_players/0x41d8c3_ComputerTaskForceTerritoryBordersTerritoryCheck.md |
| Status | written |
| Build order | 0 |
| Tracker | 669 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); other_territory:ptr@[ebp+0xc] (territory record) |
| Returns | u32@eax 1 when both are set and the other territory is a neighbor of the first (bit in its +0x5c0 mask); else 0 |
| Reads | territory+0x5c0:i16 neighbor bit masks (7 values, neighbor number = value x 16 + bit); 0x4f241e:ptr territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction |
| Data | none |
| Tests |  |

## What it does

Tells whether the second territory is among the first territory's neighbors (16-bit value x 16 + bit of its +0x5c0 mask, compared as record addresses); 0 when either pointer is 0.

## How it is used

Called twice by 0x41da1e in state 2: the destination against the transport's territory (+0x3c), then against its start territory (+0x38).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x41d8c3-0x41d8c6
if argument 1 == 0 or argument 2 == 0, return 0     # jumps to the frame exit ; 0x41d8c7-0x41d8d5
i32 word_index = 0                                               ; 0x41d8d7
while word_index < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41d91a-0x41d91d
    ptr territory = argument 1                                   ; 0x41d8d9
    i16 bits = i16[territory + 0x5c0 + word_index * 2]     # neighbor mask 16-bit value (only the low 16 bits of the register are loaded) ; 0x41d8dc
    i32 bit = 0                                                  ; 0x41d8e4
    while bits != 0 and bit < 16 (signed)     # 16-bit test, tested before each pass ; 0x41d8e6, 0x41d90f-0x41d917
        if (bits & 1) != 0                                       ; 0x41d8e8-0x41d8ea
            ptr neighbor = 0x4f241e + ((word_index << 4) + bit) * 0x6ce     # territory record 16-bit value x 16 + bit (imul lower 32 bits kept) ; 0x41d8ec-0x41d8f9
            if neighbor == argument 2                           ; 0x41d8ff-0x41d902
                return 1     # jumps to the frame exit           ; 0x41d904-0x41d909
            end
        end
        bit = bit + 1                                            ; 0x41d90b
        bits = trunc16(bits >> 1)     # 16-bit shift, signed, rounds toward minus infinity ; 0x41d90c
    end
    word_index = word_index + 1                                  ; 0x41d919
end
return 0                                                         ; 0x41d91f
frame pop ebx; pop ebp; ret 8                                    ; 0x41d921-0x41d923
```
