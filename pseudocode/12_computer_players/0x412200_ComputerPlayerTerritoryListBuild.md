# 0x412200 ComputerPlayerTerritoryListBuild
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412200 |
| Name | ComputerPlayerTerritoryListBuild |
| Range | 0x412200-0x412293 147 sha256:e990b127c572c1ecff2ae348c056aa787c43d758a3aacc22a9e1a03b4ae77d1c |
| System | 12 |
| File | 12_computer_players/0x412200_ComputerPlayerTerritoryListBuild.md |
| Status | written |
| Build order | 0 |
| Tracker | 474 |
| Rules | F33.15 (.344005) |
| Arguments | stdcall ret 8; player:ptr@[ebp+8] (player record, 0x4ed50c + 0x25e x player); list:ptr@[ebp+0xc] (the colony's territory list 0x4b4d60, 10-byte entries) |
| Returns | none |
| Reads | player + 0x0 (u8 player number); 0x4ed500:u32 turn number; 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (end bound); 0x4f2aec:territory record 1 (start); territory + 0x20 (u8 owner) |
| Writes | 0x470c0c:u32 player number of the last list built (never read); 0x470c10:u32 turn of the last list built (never read); list entry + 0x0 (ptr territory), + 0x4 (ptr next entry), + 0x8 (u16 0) |
| Random | none |
| Calls | none |
| Called by | 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests |  |

## What it does

Rebuilds the colony's territory list: every territory 1 to the territory count whose owner is the player, in map order, as a ring of 10-byte entries (territory, next entry, a 16-bit value set to 0) whose last entry points back to the first. It also stores the player number and the turn in 0x470c0c and 0x470c10.

## How it is used

Run on the host by the orders step 0x4362ca for each computer colony (type 3 or more) in slot order, with 0x4b4d60, just before the territory counts 0x4206f5 (F33.15 .344005).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x412200-0x412205
ptr list = argument 2     # the colony's territory list 0x4b4d60: 10-byte entries ; 0x412206
ptr player = argument 1     # player record                      ; 0x412209
i32 entry_count = 0                                              ; 0x41220c
u32[0x470c0c] list_player_number = sx8(i8[player + 0x0])     # player number; nothing reads it ; 0x41220e-0x412211
u32[0x470c10] list_turn_number = u32[0x4ed500]     # 0x4ed500 turn number; nothing reads 0x470c10 ; 0x412217-0x41221d
ptr territory = 0x4f2aec     # 0x4f2aec territory record 1; territory 0 is never listed ; 0x412223
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # 0x4f241e territory records, 0x6ce bytes each; 0x47fb68 territory count; so territories 1 to the count; the jump at 0x412228 enters at this test ; 0x412228, 0x412275-0x41228a
    if u8[territory + 0x20] == u8[player + 0x0]     # owner is the player ; 0x41222a-0x41222f
        u32[list + entry_count * 10 + 0x0] = territory           ; 0x412231-0x412234
        u32[list + entry_count * 10 + 0x4] = list     # next entry: back to the first, closing the ring ; 0x412237-0x41223a
        u16[list + entry_count * 10 + 0x8] = 0                   ; 0x41223e-0x412241
        if entry_count != 0                                      ; 0x412248-0x41224a
            u32[list + (entry_count - 1) * 10 + 0x4] = list + entry_count * 10     # the previous entry's next is this entry ; 0x41224c-0x41225c
        else
            u32[list + 0x4] = list     # the first entry points to itself (already written above) ; 0x41225e-0x41226a
        end
        entry_count = entry_count + 1                            ; 0x41226e
    end
    territory = territory + 0x6ce                                ; 0x41226f
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x41228c-0x412290
```
