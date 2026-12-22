# 0x4188f5 GovernmentMinisterCoastalTerritoryWithoutShipyardFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4188f5 |
| Name | GovernmentMinisterCoastalTerritoryWithoutShipyardFind |
| Range | 0x4188f5-0x41893e 73 sha256:f471936c3b0b07592fec66355ee3f9f0bb2e22fa3205f2f8f5035e04077853dd |
| System | 12 |
| File | 12_computer_players/0x4188f5_GovernmentMinisterCoastalTerritoryWithoutShipyardFind.md |
| Status | written |
| Build order | 1 |
| Tracker | 587 |
| Rules | F33.11 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | ptr@eax the first territory of the colony's list that the player owns, has colonists, borders an ocean territory and has no Shipyard or Hydroport; 0 when there is none |
| Reads | 0x4b4d60:the colony's territory list ring, first entry (10-byte entries: + 0 territory pointer, + 4 next entry; filled by 0x412200; the address is used as a number, the start and end of the walk); entry + 0 (ptr territory), + 4 (ptr next entry); territory + 0x20 (i8 owner), + 0x30 (u16 population), + 0x5e8 (u16 family 7 count: Shipyard or Hydroport) |
| Writes | none |
| Random | none |
| Calls | 0x428ddf TerritoryBordersTerritoryOfTerrain |
| Called by | 0x41893e GovernmentMinisterScore |
| Data | none |
| Tests |  |

## What it does

Walks the colony's territory list 0x4b4d60 and returns the first territory the player owns (+0x20) with colonists (+0x30 not 0) that borders an ocean territory (0x428ddf with terrain 0) and has no family 7 building (+0x5e8 = 0); else 0 (F33.11 .305243).

## How it is used

Called by the Government minister's score 0x41893e after turn 20, which only tests the result for 0 when it decides on a Shipyard.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x4188f5-0x4188f9
ptr entry = 0x4b4d60     # first entry of the colony's territory list ring (10-byte entries: + 0 territory, + 4 next entry) ; 0x4188fa
while entry != 0x4b4d60     # tested at the end of each pass; the first pass always runs ; 0x41892e-0x418934
    ptr territory = u32[entry + 0]                               ; 0x4188ff
    if sx8(i8[territory + 0x20]) == argument 1     # owner is the player ; 0x418901-0x418908
        if u16[territory + 0x30] != 0     # population: has colonists ; 0x41890a-0x41890f
            if TerritoryBordersTerritoryOfTerrain 0x428ddf(territory, 0) != 0     # borders an ocean territory ; 0x418911-0x41891b
                if u16[territory + 0x5e8] == 0     # family 7 count (Shipyard or Hydroport) is 0 ; 0x41891d-0x418925
                    return territory     # jumps to the frame exit ; 0x418927-0x418929
                end
            end
        end
    end
    entry = u32[entry + 4]     # next entry                      ; 0x41892b
end
return 0                                                     ; 0x418936
frame pop esi; pop ebx; pop ebp; ret 4                       ; 0x418938-0x41893b
```
