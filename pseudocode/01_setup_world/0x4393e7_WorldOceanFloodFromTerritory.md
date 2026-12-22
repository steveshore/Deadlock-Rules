# 0x4393e7 WorldOceanFloodFromTerritory
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4393e7 |
| Name | WorldOceanFloodFromTerritory |
| Range | 0x4393e7-0x439469 130 sha256:9c369be8bf12514eb8efddc0644f186dfc27f845c54b1d5547699d7b1c8184ff |
| System | 1 |
| File | 01_setup_world/0x4393e7_WorldOceanFloodFromTerritory.md |
| Status | written |
| Build order | 0 |
| Tracker | 1223 |
| Rules | F18.2 |
| Arguments | stdcall ret 4; territory:ptr@[ebp+8] (territory record to turn into ocean) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x4d2d18:i32 ocean territories still to make in this try; 0x4d2d14:i32 ocean territories made in this try; 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); territory + 0x21 (u8 terrain, 0 ocean), + 0x5c0 (i16 x 7 neighbor set, bit per territory 0 to 111) |
| Writes | 0x4d2d18:i32 ocean territories still to make (minus 1 per territory made); 0x4d2d14:i32 ocean territories made (plus 1 per territory made); territory + 0x21 (u8 terrain, set to 0 ocean) |
| Random | none |
| Calls | 0x4393e7 WorldOceanFloodFromTerritory |
| Called by | 0x4393e7 WorldOceanFloodFromTerritory; 0x439469 WorldTerrainAndOceansRoll |
| Data | none |
| Tests | T3-0x4393e7-01 |

## What it does

Ocean flood of F18.2 .447970: while some ocean size remains (0x4d2d18 above 0) and the territory is land, makes it ocean, counts it (0x4d2d14 up, 0x4d2d18 down) and calls itself on each land neighbor in its neighbor set, in territory number order, depth first, stopping once the size is reached.

## How it is used

The ocean step of 0x439469 sets 0x4d2d18 to the try's size and 0x4d2d14 to 0, then calls it (0x4395a0) on a randomly chosen start territory; it then takes 0x4d2d14 off the target.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi     ; 0x4393e7-0x4393ec
if i32[0x4d2d18] > 0 (signed) and u8[argument 1 + 0x21] != 0     # ocean size still to make; argument 1 is the territory record, its terrain not yet ocean ; 0x4393ed-0x4393fd
{
    i32[0x4d2d14] = i32[0x4d2d14] + 1     # territories made into ocean ; 0x4393ff
    i32[0x4d2d18] = i32[0x4d2d18] - 1                            ; 0x439405
    u8[argument 1 + 0x21] = 0     # terrain: ocean ; 0x43940b-0x43940e
    i32 word = 0     # neighbor set 16-bit value 0 to 6, territories 16 x 16-bit value to 16 x 16-bit value + 15 ; 0x439412
    while word < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43945d-0x439460
    {
        i32 bits = sx16(i16[argument 1 + 0x5c0 + word * 2])     # neighbor set 16-bit value ; 0x439414-0x439417
        i32 bit = 0                                              ; 0x43941f
        while i32[0x4d2d18] > 0 (signed) and bits != 0 and bit < 16 (signed)     # tested at the top ; 0x439421, 0x43944a-0x43945a
        {
            if (bits & 1) != 0                                   ; 0x439423-0x439426
            {
                ptr neighbor = 0x4f241e + (word * 16 + bit) * 0x6ce     # territory record of the neighbor; signed product, lower 32 bits kept ; 0x439428-0x439435
                if u8[neighbor + 0x21] != 0                     ; 0x43943b-0x43943f
                {
                    WorldOceanFloodFromTerritory 0x4393e7(neighbor)     # depth first ; 0x439441-0x439442
                }
            }
            bit = bit + 1                                        ; 0x439447
            bits = bits >> 1     # signed shift, rounds toward minus infinity ; 0x439448
        }
        word = word + 1                                          ; 0x43945c
    }
}
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x439462-0x439466
```
