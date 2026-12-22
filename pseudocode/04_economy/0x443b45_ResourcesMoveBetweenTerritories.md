# 0x443b45 ResourcesMoveBetweenTerritories
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443b45 |
| Name | ResourcesMoveBetweenTerritories |
| Range | 0x443b45-0x443b8f 74 sha256:cfffe27f8b2160c0aa7be61c67d19b7d49502cc8f83a23c680cd4d217b83c92f |
| System | 4 |
| File | 04_economy/0x443b45_ResourcesMoveBetweenTerritories.md |
| Status | written |
| Build order | 0 |
| Tracker | 1448 |
| Rules | R7 |
| Arguments | stdcall ret 12; source:ptr@[ebp+8] (territory record); destination:ptr@[ebp+0xc] (territory record); amounts:ptr@[ebp+0x10] (i32 per resource, 1 to 10 used) |
| Returns | u32@eax 1 when moved, 0 when the source lacks an amount (nothing moved) |
| Reads | amounts + 4 x resource (i32); source + 0x3a + 4 x resource (i32 stock), destination + 0x3a + 4 x resource |
| Writes | source + 0x3a + 4 x resource (i32 stock), destination + 0x3a + 4 x resource |
| Random | none |
| Calls | none |
| Called by | 0x443bb7 MoveResourcesByHandApply; 0x443c1e ResourceSaleBetweenColonies |
| Data | none |
| Tests |  |

## What it does

Moves resources between two territories (spec R6, R7): first, for resources 1 to 10 (Food to Art), when any amount is more than the source territory's stock of it (signed compare with the 32-bit stock at territory + 0x3a + 4 x resource), it returns 0 and moves nothing. Otherwise, for each resource 1 to 10, it takes the amount off the source's stock and adds it to the destination's stock (32-bit, wrapping; no upper limit here), and returns 1. Resource 0 is not touched. A negative amount passes the check and moves the other way.

## How it is used

Called by 0x443bb7, the handler of command 37 (moving resources by hand, R6), after the fee check, and by 0x443c1e (R7).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx, esi                      ; 0x443b45-0x443b49
ptr amounts = argument 3                                         ; 0x443b4a
ptr destination = argument 2                                     ; 0x443b4d
ptr source = argument 1                                          ; 0x443b50
i32 resource = 1                                                 ; 0x443b53
check: if i32[amounts + resource * 4] > i32[source + resource * 4 + 0x3a] stock (signed) ; 0x443b58-0x443b5f
{
    return 0                                                     ; 0x443b61-0x443b63
}
resource = resource + 1                                          ; 0x443b65
if resource < 11 (signed), go to check                           ; 0x443b66-0x443b69
resource = 1                                                     ; 0x443b6b
move: i32[source + resource * 4 + 0x3a] = i32[source + resource * 4 + 0x3a] - i32[amounts + resource * 4]     # wraps ; 0x443b70-0x443b73
i32[destination + resource * 4 + 0x3a] = i32[destination + resource * 4 + 0x3a] + i32[amounts + resource * 4]     # wraps ; 0x443b77-0x443b7a
resource = resource + 1                                          ; 0x443b7e
if resource < 11 (signed), go to move                            ; 0x443b7f-0x443b82
return 1                                                         ; 0x443b84
frame pop esi, ebx; pop ebp; ret 12                              ; 0x443b89-0x443b8c
```
