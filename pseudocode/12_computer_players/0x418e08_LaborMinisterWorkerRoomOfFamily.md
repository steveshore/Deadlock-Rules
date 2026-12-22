# 0x418e08 LaborMinisterWorkerRoomOfFamily
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x418e08 |
| Name | LaborMinisterWorkerRoomOfFamily |
| Range | 0x418e08-0x418e72 106 sha256:de94c7e662e4d82ddb3e916b75f2e11f08f4deab5f48f46dbbf828d0992530b4 |
| System | 12 |
| File | 12_computer_players/0x418e08_LaborMinisterWorkerRoomOfFamily.md |
| Status | written |
| Build order | 1 |
| Tracker | 595 |
| Rules | F33.13 |
| Arguments | stdcall ret 0xc; family:i32@[ebp+8] (building family wanted; the caller 0x418e72 passes the farm type's family from the building table byte 7); slot:ptr@[ebp+0xc] (the minister's slot in the player record; its byte + 0 is compared with the building's owner); list:ptr@[ebp+0x10] (first entry of the colony's territory list ring; the caller passes 0x4b4d60) |
| Returns | i32@eax the sum of WorkerLimitOfBuilding 0x4280c8 over the switched-on buildings of that family owned by the minister in the list's territories (wraps at 32 bits) |
| Reads | list entries: + 0 (ptr territory), + 4 (ptr next entry); territory+0x154+32 x square:ptr building on each of the 36 squares (0 for none); slot + 0 (u8 minister number); building + 2 (u8 flags, 0x4 switched on), + 5 (i8 family), + 0xe (u8 owning minister number) |
| Writes | none |
| Random | none |
| Calls | 0x4280c8 WorkerLimitOfBuilding |
| Called by | 0x418e72 LaborMinisterWantedBuildingsPlace |
| Data | none |
| Tests |  |

## What it does

Adds up the worker limits (0x4280c8) of every switched-on building of the given family that belongs to the given minister, over all squares of the territories on the list: the worker room of the Labor minister's farms (F33.13 .309867).

## How it is used

Called only by the Labor minister's farm test 0x418e72, which compares its workers (+0x42) with this room.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0xc; push ebx; push esi; push edi ; 0x418e08-0x418e10
ptr entry = argument 3     # the colony's territory list ring (10-byte entries: + 0 territory, + 4 next entry) ; 0x418e11
ptr first_entry = entry     # kept at [ebp - 4]                ; 0x418e14
i32 worker_room = 0     # kept at [ebp - 0xc]                    ; 0x418e17-0x418e19
while entry != first_entry     # tested at the end of each pass; the first pass always runs ; 0x418e61-0x418e64
    ptr territory = u32[entry + 0]     # kept at [ebp - 8]       ; 0x418e1c-0x418e1e
    i32 square = 0                                               ; 0x418e21
    while square < 36 (signed)     # tested at the end of each pass; the first pass always runs ; 0x418e59-0x418e5c
        ptr building = u32[territory + 0x154 + square * 32]     # building on the square, 0 for none (shift by 5 wraps) ; 0x418e23-0x418e2b
        if building != 0                                         ; 0x418e32-0x418e34
            ptr slot = argument 2     # minister slot of the player record ; 0x418e36
            if u8[slot + 0] == u8[building + 0xe]     # the building belongs to this minister ; 0x418e39-0x418e3e
                if (u8[building + 2] & 4) != 0     # switched on ; 0x418e40-0x418e44
                    if sx8(i8[building + 5]) == argument 1     # family wanted ; 0x418e46-0x418e4d
                        worker_room = worker_room + WorkerLimitOfBuilding 0x4280c8(building)     # the sum wraps ; 0x418e4f-0x418e55
                    end
                end
            end
        end
        square = square + 1                                      ; 0x418e58
    end
    entry = u32[entry + 4]     # next entry                      ; 0x418e5e
end
return worker_room                                               ; 0x418e66
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0xc  ; 0x418e69-0x418e6f
```
