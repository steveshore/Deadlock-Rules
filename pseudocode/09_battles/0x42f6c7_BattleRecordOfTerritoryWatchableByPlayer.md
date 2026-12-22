# 0x42f6c7 BattleRecordOfTerritoryWatchableByPlayer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42f6c7 |
| Name | BattleRecordOfTerritoryWatchableByPlayer |
| Range | 0x42f6c7-0x42f731 106 sha256:a1597edf6baedc6d7592dcc4d7888560ab4d211d8270829035cb6ae0dd7259b2 |
| System | 9 |
| File | 09_battles/0x42f6c7_BattleRecordOfTerritoryWatchableByPlayer.md |
| Status | written |
| Build order | 0 |
| Tracker | 1009 |
| Rules | F23.3; F37.9 |
| Arguments | stdcall ret 8; territory_number:i32@[ebp+8]; player:i32@[ebp+0xc] (player number) |
| Returns | ptr@eax the first of this turn's battle records for the territory in which the player was attacker or defender or is in the player mask, or 0 when there is none |
| Reads | 0x4d03c4:ptr battle records (32 records of 0x68 bytes; the address is used as the base), + 0x2 (ptr territory record), + 0x6 (i16 defending player), + 0x8 (i16 attacking player), + 0xa (u8 player mask of the colonies in the battle); 0x4bfdb8:u32 battle record count; territory + 0x1a (i16 territory number) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x4357dc CombatReportCommand; 0x44269b StartOfTurnMessagesPost; 0x44b63f WorldMapViewSatelliteTerritoryMarkersDraw; 0x44b794 WorldMapViewSatellitePictureDraw; 0x457d00 CombatReportPickerWatchableBattleTerritoriesMark |
| Data | none |
| Tests |  |

## What it does

Looks through this turn's battle records in order and gives the first one fought in the territory with the number given in which the player was the defender (+ 0x6) or the attacker (+ 0x8) or has its bit in the player mask (+ 0xa); 0 when there is none.

## How it is used

Used for the battles a player can watch: the Combat Report 0x4357dc (any territory with one, and the battle to replay), the start-of-turn message 30 0x44269b (F23.2), the map markers 0x44b63f and overview map 0x44b794 (UI U4.5), and the territory picker marking 0x457d00, which asks for players 0 to 6 one by one.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi    ; 0x42f6c7-0x42f6cc
i32 player = argument 2     # player number                     ; 0x42f6cd
i32 territory_number = argument 1                                ; 0x42f6d0
ptr records = 0x4d03c4     # battle records, 0x68 bytes each     ; 0x42f6d3
u32 index = 0                                                    ; 0x42f6d8
while index < u32[0x4bfdb8] battle record count (unsigned)     # tested first ; 0x42f6da, 0x42f720-0x42f726
    ptr territory = u32[records + index * 0x68 + 0x2]     # the record's territory record ; 0x42f6dc-0x42f6df
    if territory_number == sx16(i16[territory + 0x1a]) territory number ; 0x42f6e3-0x42f6e9
        if player == sx16(i16[records + index * 0x68 + 0x6]), go to found     # defender ; 0x42f6eb-0x42f6f5
        if player == sx16(i16[records + index * 0x68 + 0x8]), go to found     # attacker ; 0x42f6f7-0x42f701
        if ((1 << player) & zx8(u8[records + index * 0x68 + 0xa])) != 0     # player mask; shift count is the low 5 bits of player ; 0x42f703-0x42f716
            found: return records + index * 0x68                 ; 0x42f718-0x42f71d
        end
    end
    index = index + 1                                            ; 0x42f71f
end
return 0                                                         ; 0x42f728
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x42f72a-0x42f72e
```
