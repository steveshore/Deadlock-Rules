# 0x4147e7 GovernmentMinisterUnfinishedShipyardExists
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4147e7 |
| Name | GovernmentMinisterUnfinishedShipyardExists |
| Range | 0x4147e7-0x41483c 85 sha256:bdaab94e7151fa5bba2d192b42b9d21ce423d46aef89fe4496763177e2cab265 |
| System | 12 |
| File | 12_computer_players/0x4147e7_GovernmentMinisterUnfinishedShipyardExists.md |
| Status | written |
| Build order | 0 |
| Tracker | 512 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | i32@eax 1 when a Shipyard under construction owned by the Government minister stands in a territory the player owns, else 0 |
| Reads | 0x521e3e-0x56545e building records (1,000 of 0x114 bytes): + 0x4 (i8 type), + 0x8 (i16 territory number), + 0xe (i8 owning minister), + 0x14 (u16 labor left); 0x4f243e:i8 territory owner (territory records 0x4f241e + 0x20, 0x6ce bytes each); 0x56545e:end of the building records (the address is used as a number, the loop end) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41483c ComputerPlayerBuildUpOneStepScriptChoose |
| Data | buildings.csv; computer_players.json#tables.ministers |
| Tests | T3-0x4147e7-01 |

## What it does

Returns 1 at the first building record that is a Shipyard (type 23) with labor left (+0x14 not 0), owned by minister 2 (Government) and in a territory the player owns; else 0.

## How it is used

Bob's one-step script 0x41483c picks a Shipyard for the Government minister when it wants one or this returns 1 (F33.16).

## Pseudocode

```
frame push ebp; mov ebp, esp                                 ; 0x4147e7-0x4147e8
i32 player = argument 1                                      ; 0x4147ea
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes ; 0x4147ed
while building < 0x56545e (unsigned)     # tested before each pass (jumps to the test first); 0x56545e is the end of the building records ; 0x4147f2, 0x41482f-0x414834
{
    if sx8(i8[building + 0x4]) == 23 and u16[building + 0x14] != 0 and sx8(i8[building + 0xe]) == 2     # a Shipyard, unfinished (labor left), owned by the Government minister ; 0x4147f4-0x41480b
    {
        if player == sx8(i8[0x4f243e + sx16(i16[building + 0x8]) * 0x6ce]), return 1     # territory owner (signed product, lower 32 bits kept) ; 0x41480d-0x414828
    }
    building = building + 0x114                              ; 0x41482a
}
return 0                                                     ; 0x414836
frame pop ebp; ret 4                                         ; 0x414838-0x414839
```
