# 0x41d850 ComputerTaskForceLandingTerritoryFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41d850 |
| Name | ComputerTaskForceLandingTerritoryFind |
| Range | 0x41d850-0x41d8c3 115 sha256:426ea2dd62a54a7d95685650474a997a7e43e283e6e323fc48d9398d143bbc1f |
| System | 12 |
| File | 12_computer_players/0x41d850_ComputerTaskForceLandingTerritoryFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 668 |
| Rules | F33.15 |
| Arguments | stdcall ret 0x10; task_force:ptr@[ebp+8] (a task-force record, 0x84 bytes, 0x4b6904 + 0x420 x player + 0x84 x index); sea_continent:i32@[ebp+0xc] (continent of the transport's start territory); target_continent:i32@[ebp+0x10] (the task force's +0x14); owner_test:u32@[ebp+0x14] (0: take the first match; else prefer unowned or own territories; the only caller passes 1) |
| Returns | ptr@eax the landing territory: with owner_test 0 the first match; else the first match that is unowned or the task force's player's, else the first match owned by another player; 0 when there is no match |
| Reads | 0x47fb68:i16 territory count; 0x4f2aec:ptr territory record 1, the loop start (the address is used as a number); 0x4f241e:ptr territory records, 0x6ce bytes each, territory n at 0x4f241e + 0x6ce x n (the address is used as a number); territory+0x20:i8 owner (-1 none); territory+0x22:i8 continent number; territory+0x5d0:u32 neighbor continents (bit per continent of a neighbor); task_force+0xa:i16 player |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x41da1e ComputerTaskForceColonizeContinentAndTransportUnitsAction |
| Data | none |
| Tests |  |

## What it does

Over territories 1 to the territory count, finds the landing of a Colonize Cont. or Transport Units task force: a territory on the target continent with the sea continent's bit in its neighbor continents (+0x5d0). With owner_test set, the first such that is unowned or the task force's player's wins, else the first such of another player.

## How it is used

Called by 0x41da1e in state 1 once all members are at the pickup, with owner_test 1.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41d850-0x41d855
i32 sea_continent = argument 2                                   ; 0x41d856
ptr task_force = argument 1                                      ; 0x41d859
ptr fallback = 0     # first match owned by another player       ; 0x41d85c
ptr territory = 0x4f2aec     # territory record 1                ; 0x41d85e
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # territories 1 to the territory count, tested before each pass (imul lower 32 bits kept) ; 0x41d863, 0x41d8a3-0x41d8b8
    if sx8(i8[territory + 0x22]) == argument 3     # on the target continent ; 0x41d865-0x41d86c
        if ((1 << sea_continent) & u32[territory + 0x5d0]) != 0     # borders the sea continent (shift count taken mod 32) ; 0x41d86e-0x41d87d
            if argument 4 == 0, return territory     # no owner test: the first match; jumps to the frame exit ; 0x41d87f-0x41d883
            if sx8(i8[territory + 0x20]) + 1 == 0, return territory     # owner -1, unowned ; 0x41d885-0x41d88a
            if sx8(i8[territory + 0x20]) == sx16(i16[task_force + 0xa]), return territory     # owned by the task force's player ; 0x41d88c-0x41d896
            if fallback == 0, fallback = territory               ; 0x41d898-0x41d89c
        end
    end
    territory = territory + 0x6ce                                ; 0x41d89e
end
return fallback     # 0 when there was no match                  ; 0x41d8ba
frame pop edi; pop esi; pop ebx; pop ebp; ret 0x10               ; 0x41d8bc-0x41d8c0
```
