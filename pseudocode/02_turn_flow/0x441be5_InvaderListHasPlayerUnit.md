# 0x441be5 InvaderListHasPlayerUnit
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x441be5 |
| Name | InvaderListHasPlayerUnit |
| Range | 0x441be5-0x441c11 44 sha256:001852531ac2dd93a19a5023918c043ac7e268a4042cdee1b51340abe7a6f7d8 |
| System | 2 |
| File | 02_turn_flow/0x441be5_InvaderListHasPlayerUnit.md |
| Status | written |
| Build order | 0 |
| Tracker | 1398 |
| Rules | F23.6 |
| Arguments | stdcall ret 8; territory:ptr@[ebp+8] (territory record); player:i32@[ebp+0xc] (player number) |
| Returns | i32@eax 1 when one of the player's units is in the territory's invader list, else 0 |
| Reads | territory+0x7a:ptr head of the invader list (units in a territory their colony does not own); unit+0x8:i8 owner (player number); unit+0x54:ptr next unit in the list (0 ends it) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x441c11 SeenLevelOfTerritoryForPlayer |
| Data | none |
| Tests |  |

## What it does

Walks the territory's invader list (+0x7a, linked by unit +0x54) and returns 1 at the first unit whose owner byte (+0x8, signed) equals the player number, or 0 when the list holds none; units on covert missions count, as F23.6 says.

## How it is used

The seen-level routine 0x441c11 (F23.6) calls it for the territory itself (level 3 when it returns 1) and for each usable neighbor not owned by the player.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x441be5-0x441be6
i32 player = argument 2                                          ; 0x441be8
ptr territory = argument 1                                       ; 0x441beb
ptr unit = u32[territory + 0x7a]     # head of the territory's invader list ; 0x441bee
while unit != 0     # tested first here, then at the end of each pass ; 0x441bf1-0x441bf3, 0x441c07-0x441c09
    if sx8(i8[unit + 0x8]) == player     # the unit's owner      ; 0x441bf5-0x441bfb
        return 1     # jumps to the frame exit                   ; 0x441bfd-0x441c02
    end
    unit = u32[unit + 0x54]     # next unit in the list          ; 0x441c04
end
return 0                                                         ; 0x441c0b
frame pop ebp; ret 8                                             ; 0x441c0d-0x441c0e
```
