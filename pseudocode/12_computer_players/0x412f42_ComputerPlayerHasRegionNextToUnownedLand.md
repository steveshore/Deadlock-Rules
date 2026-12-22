# 0x412f42 ComputerPlayerHasRegionNextToUnownedLand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x412f42 |
| Name | ComputerPlayerHasRegionNextToUnownedLand |
| Range | 0x412f42-0x412f75 51 sha256:31602802c65969e8c02087c3703062165fa35ebe6aa77751e19dc555925a84d8 |
| System | 12 |
| File | 12_computer_players/0x412f42_ComputerPlayerHasRegionNextToUnownedLand.md |
| Status | written |
| Build order | 0 |
| Tracker | 493 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | i32@eax 1 when one of the player's regions has unowned land next to it, else 0 |
| Reads | 0x4bb938 region records, 32 of 0x6a bytes: region + 0x4:i16 owner, + 0x12:u16 unowned land neighbors; 0x4bc678: end of the region records, the loop bound only |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x411652 SenatorBobTurn |
| Data | none |
| Tests | T3-0x412f42-01 |

## What it does

Returns 1 when a region record owned by the player (+ 0x4) has unowned land neighbors (+ 0x12 not 0), else 0 (spec F33.16 .349131, step 2 of Senator Bob's war decision).

## How it is used

Senator Bob's turn 0x411652 (0x4116a2): a 1 ends the war decision, so Bob starts no war of his own while a region can still expand.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x412f42-0x412f43
i32 player = argument 1                                          ; 0x412f45
ptr region = 0x4bb938     # region records, 32 of 0x6a bytes     ; 0x412f48
while region < 0x4bc678 (unsigned)     # end of the region records; the code jumps to this test first ; 0x412f4d, 0x412f68-0x412f6d
    if sx16(i16[region + 0x4]) == player and u16[region + 0x12] != 0     # owner; unowned land neighbors ; 0x412f4f-0x412f5c
        return 1     # jumps to the frame exit                   ; 0x412f5e-0x412f63
    end
    region = region + 0x6a                                       ; 0x412f65
end
return 0                                                         ; 0x412f6f
frame pop ebp; ret 4                                             ; 0x412f71-0x412f72
```
