# 0x413b08 ComputerPlayerBuildingsWithoutMinisterAssign
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x413b08 |
| Name | ComputerPlayerBuildingsWithoutMinisterAssign |
| Range | 0x413b08-0x413bae 166 sha256:74848400f36b9e2e66105f17552103dd5083499136ea1542ccf1ffbcd98ebd2b |
| System | 12 |
| File | 12_computer_players/0x413b08_ComputerPlayerBuildingsWithoutMinisterAssign.md |
| Status | written |
| Build order | 0 |
| Tracker | 500 |
| Rules | F33.3 (.295569) |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x521e3e-0x5243fa building records 0 to 34 (0x114 bytes each): + 0x4 (i8 type, 0 record free), + 0x5 (i8 family), + 0x8 (i16 territory number), + 0xe (u8 owning minister); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x20, 0x6ce bytes each); 0x413b50 index table (15 bytes, family to case) and 0x413b5f jump table (6 entries), in the code section; 0x5243fa:building record 35 (the address is used as a number, the loop end: only records 0 to 34 are seen) |
| Writes | building + 0xe (u8 owning minister: 1 War, 3 Commerce, 4 Technology, 5 Labor) |
| Random | none |
| Calls | none |
| Called by | 0x411652 SenatorBobTurn; 0x411957 WilliamTheCoolTurn; 0x411b81 PsychoPsusieTurn; 0x411d33 SpyderTheSpoilerTurn; 0x411f14 TechademusTurn |
| Data | buildings.csv; computer_players.json#tables.ministers |
| Tests | T3-0x413b08-01 |

## What it does

Gives each building record in use, in a territory the player owns and with minister 0 at +0xe, a minister by family: 1, 2, 3 Commerce; 4, 7, 8, 9, 10, 12 War; 5, 11 Technology; 6, 13 Labor; 0 and 14 none; then a City Center (type 33) is set to War again. Only building records 0 to 34 are looked at: the loop ends at 0x5243fa, record 35.

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x413b08-0x413b09
i32 player = argument 1                                      ; 0x413b0b
ptr building = 0x521e3e     # building records, 0x114 bytes each ; 0x413b0e
while building < 0x5243fa (unsigned)     # tested before each pass (jumps to the test first); 0x5243fa is record 35, so only records 0 to 34 are seen ; 0x413b13, 0x413b9f-0x413ba4
{
    if u8[building + 0x4] != 0 and player == sx8(i8[0x4f243e + sx16(i16[building + 0x8]) * 0x6ce]) and u8[building + 0xe] == 0     # in use, in the player's territory (territory owner, signed product, lower 32 bits kept), minister 0 ; 0x413b18-0x413b38
    {
        i32 family = sx8(i8[building + 0x5])                 ; 0x413b3a
        if family <= 14 (unsigned)                           ; 0x413b3e-0x413b41
        {
            switch family     # through u8[0x413b50 + family], index table 0x413b50 (15 bytes), then jump table 0x413b5f (6 entries); cl only, the upper bits of ecx are already 0 ; 0x413b43-0x413b49
                case family 6 or 13 (culture buildings, housing): u8[building + 0xe] = 5     # Labor ; 0x413b77-0x413b7b
                case family 1, 2 or 3 (farms, mines, power plants and Art Complex): u8[building + 0xe] = 3     # Commerce ; 0x413b7d-0x413b81
                case family 4, 7, 8, 9, 10 or 12 (factories, Shipyard and Hydroport, airports, City Center, missile buildings, Fuel Depot): u8[building + 0xe] = 1     # War ; 0x413b83-0x413b87
                case family 5 or 11 (research buildings, Native Shrine): u8[building + 0xe] = 4     # Technology ; 0x413b89
                # case family 0 or 14 (none, defenses): nothing; index entries 0 and 1 jump straight to 0x413b8d
            end
        }
        if sx8(i8[building + 0x4]) == 33, u8[building + 0xe] = 1     # City Center type: War ; 0x413b8d-0x413b96
    }
    building = building + 0x114                              ; 0x413b9a
}
frame pop ebp; ret 4                                         ; 0x413baa-0x413bab
```
