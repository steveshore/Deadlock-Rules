# 0x4197d4 TechnologyMinisterResearchStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4197d4 |
| Name | TechnologyMinisterResearchStart |
| Range | 0x4197d4-0x41983b 103 sha256:bb51ffb76a7621b7682122ab6523db0146379a634e395d31b17d9b406c1fc90f |
| System | 12 |
| File | 12_computer_players/0x4197d4_TechnologyMinisterResearchStart.md |
| Status | written |
| Build order | 24 |
| Tracker | 603 |
| Rules | F33.1 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); technology:i32@[ebp+0xc] (technology number chosen) |
| Returns | none (eax is left as SendResearchChoice 0x445e48 left it) |
| Reads | 0x498c00:i16 technology table + 0x1c level (40-byte records from 0x498be4, technology t at 0x498c00 + 40 x t); 0x498d74:i16 Chaos Computers known-by-player bits (technology 10); 0x498c5c:i16 Electronics known-by-player bits (technology 3) |
| Writes | none (SendResearchChoice 0x445e48 writes) |
| Random | none |
| Calls | 0x445e48 SendResearchChoice |
| Called by | 0x41983b TechnologyMinisterResearchChoose |
| Data | technologies.csv |
| Tests |  |

## What it does

Starts research of the chosen technology with command 32 (SendResearchChoice 0x445e48), except when the technology is level 3 or higher, no player knows Chaos Computers and the player is player 0: then it starts Chaos Computers (10) if the player knows Electronics, else Electronics (3). The test (1 << player) AND (1 when the Chaos Computers bits are 0, else 0) is not 0 only for player 0, so players 1 to 6 always start the chosen technology.

## How it is used

Called by the research choice 0x41983b with the first allowed technology of the personality's list (0x4198a5) or with the winning minister's wish (0x4199b1) (F33.1).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                    ; 0x4197d4-0x4197d7
i32 technology = argument 2                                  ; 0x4197d8
i32 player = argument 1                                      ; 0x4197db
if sx16(i16[0x498c00 + technology * 40]) >= 3 (signed)     # technology level (technology table + 0x1c); index technology x 5 x 8 ; 0x4197de-0x4197ea
{
    u32 player_bit = 1 << player                             ; 0x4197ec-0x4197f3
    i32 chaos_computers_known_by = sx16(i16[0x498d74])     # Chaos Computers known-by bits (technology 10) ; 0x4197f5
    u32 nobody_knows = 1 if chaos_computers_known_by == 0, else 0     # cmp 1, sbb, neg ; 0x4197fc-0x419801
    if player_bit & nobody_knows != 0     # true only for player 0 (bit 0 of 1 << player), when no player knows Chaos Computers ; 0x419803-0x419805
    {
        if (1 << player) & sx16(i16[0x498c5c]) != 0     # Electronics known-by bits (technology 3) ; 0x419807-0x419819
            SendResearchChoice 0x445e48(player, 10)     # Chaos Computers ; 0x41981b-0x41981e
        else
            SendResearchChoice 0x445e48(player, 3)     # Electronics ; 0x419825-0x419828
        end
        go to done                                           ; 0x419823, 0x41982d
    }
}
SendResearchChoice 0x445e48(player, technology)     # edx still holds the technology here ; 0x41982f-0x419831
done: frame pop ebx; pop ebp; ret 8                          ; 0x419836-0x419838
```
