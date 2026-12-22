# 0x4199cb TechnologyMinisterResearchBuildingWanted
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4199cb |
| Name | TechnologyMinisterResearchBuildingWanted |
| Range | 0x4199cb-0x419a81 182 sha256:0ba4c78df210dd5a79b06aa620ffe4bd871ad05e0862c0cec1fbfb0eda1dee6a |
| System | 12 |
| File | 12_computer_players/0x4199cb_TechnologyMinisterResearchBuildingWanted.md |
| Status | written |
| Build order | 1 |
| Tracker | 605 |
| Rules | F33.2; F33.4 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); slot:ptr@[ebp+0xc] (the Technology minister's slot in the player record) |
| Returns | i32@eax building type wanted: 19 Collective Tech Lab, 18 Tech Lab, 17 University, or 0 for none |
| Reads | 0x47fb5c:u8 computer flags (0x20 Hog Tied); 0x470c30:i32 research-building cap by player number (7 entries, set by the personality setup); 0x4ed500:i32 turn number; slot + 0x42 (i16 workers, labor); 0x497cc1:i8 building table + 0x25 technology of building type 19 (40-byte records from 0x4979a4); 0x497c99:i8 the same for building type 18; 0x498be4:i16 technology table + 0 known-by-player bits (40-byte records); its own stack: 33 x 15 building counts at [ebp-0x7bc], whole colony family 5 at [ebp-0x28] |
| Writes | its own count buffer, filled by 0x4138e1; through 0x4138e1 also 0x4b5208-0x4b5216:u16 the 7 ocean-neighbor values, cleared and refilled for the Technology minister's buildings (War orders refill them before 0x41c995 reads them) |
| Random | none |
| Calls | 0x4138e1 ComputerPlayerMinisterBuildingCountsByContinentAndFamily |
| Called by | 0x419e21 TechnologyMinisterScore |
| Data | buildings.csv; technologies.csv; computer_players.json#tables.personality_setup |
| Tests |  |

## What it does

Counts the Technology minister's buildings (0x4138e1 with minister 4) and wants a research building only when Hog Tied (flag 0x20) is off, its University-family count is below the player's cap 0x470c30, at most turn / 8 (signed, rounding toward zero) and at most a quarter of its workers (+0x42): a Collective Tech Lab when the player knows its technology (Cortex Scanner), else a Tech Lab when it knows Chaos Computers, else a University (F33.2 .294953, F33.4 .296082).

## How it is used

Called by the Technology minister's score 0x419e21, which stores the result as its wanted building (+0x44).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x7bc; push ebx          ; 0x4199cb-0x4199d4
i32 player = argument 1                                          ; 0x4199d5
# u32 counts[33][15] at [ebp - 0x7bc]: building counts by continent row and family; counts[32][5] at [ebp - 0x28] is the whole colony's University family (research buildings)
ComputerPlayerMinisterBuildingCountsByContinentAndFamily 0x4138e1(player, 4, address of counts)     # minister 4 Technology ; 0x4199d8-0x4199e2
if (u8[0x47fb5c] & 0x20) == 0     # computer flags: 0x20 Hog Tied is off ; 0x4199e7-0x4199ee
    if i32[0x470c30 + player * 4] > i32[ebp - 0x28] (signed)     # research-building cap of the player (set by the personality setup) above counts[32][5] ; 0x4199f4-0x4199fe
        i32 turn = i32[0x4ed500]     # turn number               ; 0x419a00
        if turn < 0 (signed), turn = turn + 7     # so the shift rounds toward zero ; 0x419a05-0x419a09
        if (turn >> 3) >= i32[ebp - 0x28] (signed)     # turn / 8, signed, rounds toward zero, at least counts[32][5] ; 0x419a0c-0x419a12
            ptr slot = argument 2     # the Technology minister's slot of the player record ; 0x419a14
            if sx16(i16[slot + 0x42]) >= i32[ebp - 0x28] << 2 (signed)     # workers (labor) at least 4 x counts[32][5]; the shift wraps ; 0x419a17-0x419a23
                if ((1 << player) & sx16(i16[0x498be4 + sx8(i8[0x497cc1]) * 40])) != 0     # technology of building type 19 (building table 0x4979a4 + 40 x 19 + 0x25) known: Cortex Scanner ; 0x419a25-0x419a42
                    return 19     # Collective Tech Lab           ; 0x419a44-0x419a49
                end
                if ((1 << player) & sx16(i16[0x498be4 + sx8(i8[0x497c99]) * 40])) != 0     # technology of building type 18 (building table 0x4979a4 + 40 x 18 + 0x25) known: Chaos Computers ; 0x419a4b-0x419a68
                    return 18     # Tech Lab                      ; 0x419a6a-0x419a6f
                end
                return 17     # University                        ; 0x419a71-0x419a76
            end
        end
    end
end
return 0     # no research building wanted                       ; 0x419a78
frame pop ebx; mov esp, ebp; pop ebp; ret 8                      ; 0x419a7a-0x419a7e
```
