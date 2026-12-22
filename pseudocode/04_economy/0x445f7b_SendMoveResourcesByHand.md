# 0x445f7b SendMoveResourcesByHand
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445f7b |
| Name | SendMoveResourcesByHand |
| Range | 0x445f7b-0x445fd6 91 sha256:8fa36f463ee3b05161995a349302f4003926c5a81ef5876ae82eb3bdb96e181c |
| System | 4 |
| File | 04_economy/0x445f7b_SendMoveResourcesByHand.md |
| Status | written |
| Build order | 23 |
| Tracker | 1530 |
| Rules | R6 |
| Arguments | stdcall ret 0xc; source:ptr@[ebp+8] (territory record); destination:ptr@[ebp+0xc] (territory record of the same owner); amounts:ptr@[ebp+0x10] (i32 per resource, 1 to 10 used) |
| Returns | i32@eax the fee paid (0x443bb7), or -1 when the move was refused |
| Reads | source + 0x1a (u16 territory number), + 0x20 (i8 owner); destination + 0x1a (u16 territory number); amounts + 4 x resource (i32), resource 1 to 10 |
| Writes | none (0x443bb7 writes) |
| Random | none |
| Calls | 0x443bb7 MoveResourcesByHandApply; 0x446945 SendCommand |
| Called by | 0x434904 StockpileDropOnWorldMapTerritory |
| Data | none |
| Tests |  |

## What it does

Moves resources by hand between two territories of one owner (spec R6): runs the move 0x443bb7 on this machine and, when it was not refused, sends command 37 from the source's owner once for each resource 1 to 10 (also for an amount of 0), with the territory pair (source number << 8 | destination number), the resource and its amount.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x445f7b-0x445f83
ptr amounts = argument 3     # i32 per resource, 1 to 10 used ; 0x445f84
ptr destination = argument 2     # territory record ; 0x445f87
ptr source = argument 1     # territory record ; 0x445f8a
i32 fee = call 0x443bb7(source, destination, amounts)     # the move on this machine: the fee paid, or -1 when refused ; 0x445f8d-0x445f95
if fee != -1     # inc gives a value other than 0 ; 0x445f98-0x445f99
    u16 pair = trunc16((u16[source + 0x1a] << 8) | u16[destination + 0x1a])     # source number << 8 | destination number ; 0x445f9b-0x445fa6
    i32 resource = 1                                             ; 0x445faa
    while resource < 11 (signed)     # tested at the end of each pass; the first pass always runs ; 0x445fc5-0x445fc8
        SendCommand 0x446945(sx8(i8[source + 0x20]), 0x25, sx16(pair), resource, i32[amounts + resource * 4])     # command 37 from the source's owner, one per resource, also for an amount of 0 ; 0x445faf-0x445fbf
        resource = resource + 1                                  ; 0x445fc4
    end
end
return fee                                                       ; 0x445fca
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 0xc ; 0x445fcd-0x445fd3
```
