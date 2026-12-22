# 0x419d08 TechnologyMinisterBuildingsSwitchOn
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x419d08 |
| Name | TechnologyMinisterBuildingsSwitchOn |
| Range | 0x419d08-0x419d6a 98 sha256:b564969b9ce3370f4ffdaafd6075fced14e10c227a497b4ae2e23db8281385c4 |
| System | 12 |
| File | 12_computer_players/0x419d08_TechnologyMinisterBuildingsSwitchOn.md |
| Status | written |
| Build order | 24 |
| Tracker | 610 |
| Rules | F33.14 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number of the computer player) |
| Returns | none (eax is left as SendBuildingSettings 0x445d30 left it) |
| Reads | 0x521e3e:building records, 1,000 of 0x114 bytes (the address is used as a number, the walk's start); 0x56545e:end of the building records (the address is used as a number, the walk's end); building+0xe:i8 owning minister (4 Technology); building+0x8:i16 territory number; building+0x2:u16 flags value; 0x4f241e:territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); territory+0x20:i8 owner |
| Writes | building+0x2:u16 flags value (bit 0x4 switched on set) |
| Random | none |
| Calls | 0x445d30 SendBuildingSettings |
| Called by | 0x419e21 TechnologyMinisterScore |
| Data | none |
| Tests |  |

## What it does

Switches on every building of the Technology minister (building +0xe = 4) that stands in a territory the player owns: it sets flag 0x4 of the building's flags 16-bit value and sends it with command 26 (SendBuildingSettings 0x445d30), even when the building was already on. It walks all 1,000 building records and does not test whether a record is in use.

## How it is used

The first step of the Technology minister's score 0x419e21 each turn (F33.14 .311723), before it asks for a research building.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi  ; 0x419d08-0x419d0d
i32 player = argument 1                                      ; 0x419d0e
ptr territories = 0x4f241e     # territory records, 0x6ce bytes each ; 0x419d11
ptr building = 0x521e3e     # building records, 0x114 bytes each ; 0x419d16
while building < 0x56545e (unsigned)     # tested before each pass (jumps to the test first); 0x56545e is the end of the 1,000 records ; 0x419d1b, 0x419d5b-0x419d61
{
    if building != 0     # always true: the pointer is never 0 ; 0x419d1d-0x419d1f
    {
        if sx8(i8[building + 0xe]) == 4     # owning minister: Technology ; 0x419d21-0x419d28
        {
            i32 owner = sx8(i8[territories + sx16(i16[building + 0x8]) * 0x6ce + 0x20])     # owner of the building's territory (territory number x 0x367 x 2, signed product, lower 32 bits kept) ; 0x419d2a-0x419d34
            if player == owner                               ; 0x419d39-0x419d3b
            {
                u16[building + 0x2] = u16[building + 0x2] | 4     # flag 0x4: switched on ; 0x419d3d
                SendBuildingSettings 0x445d30(territories + sx16(i16[building + 0x8]) * 0x6ce, building)     # command 26 (signed product, lower 32 bits kept) ; 0x419d42-0x419d50
            }
        }
    }
    building = building + 0x114                              ; 0x419d55
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 4             ; 0x419d63-0x419d67
```
