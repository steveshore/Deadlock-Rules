# 0x413a44 ComputerPlayerBuildingCountsByFamily
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x413a44 |
| Name | ComputerPlayerBuildingCountsByFamily |
| Range | 0x413a44-0x413a98 84 sha256:1264f431f9656832c3ac88dccf50840015c7255f9b4530e2b5f27425a13b7c57 |
| System | 12 |
| File | 12_computer_players/0x413a44_ComputerPlayerBuildingCountsByFamily.md |
| Status | written |
| Build order | 0 |
| Tracker | 498 |
| Rules | F33.9 |
| Arguments | stdcall ret 8; player:i32@[ebp+8] (player number); counts:ptr@[ebp+0xc] (15 u32 counts, one per family; the only caller passes 0x4b5718) |
| Returns | none |
| Reads | 0x521e3e-0x56545e building records (1,000 of 0x114 bytes): + 0x5 (i8 family), + 0x8 (i16 territory number); 0x4f241e territory records (0x6ce bytes each): + 0x20 (i8 owner); 0x56545e:end of the building records (the address is used as a number, the loop end) |
| Writes | counts + 4 x family (u32), all 60 bytes cleared first |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x41800c DefenseMinisterOrders |
| Data | buildings.csv |
| Tests |  |

## What it does

Clears 15 family counts and adds 1 to the count of the family (+0x5) of every building record whose territory (+0x8) the player owns, finished or not.

## How it is used

Called only by the Defense minister's orders 0x41800c with 0x4b5718, before it chooses the territory again; the score step reads these counts a turn later (F33.9 .303821).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi             ; 0x413a44-0x413a48
ptr counts = argument 2     # 15 u32 counts, one per family  ; 0x413a49
i32 player = argument 1                                      ; 0x413a4c
call 0x45f34c(counts, 0, 0x3c)     # memset: clear the 15 counts ; 0x413a4f-0x413a59
ptr building = 0x521e3e     # building records, 1,000 of 0x114 bytes ; 0x413a5c
while building < 0x56545e (unsigned)     # tested before each pass (jumps to the test first); 0x56545e is the end of the building records ; 0x413a61, 0x413a8b-0x413a90
{
    if building != 0     # never false                       ; 0x413a63-0x413a65
    {
        if player == sx8(i8[0x4f241e + sx16(i16[building + 0x8]) * 0x6ce + 0x20])     # owner of the building's territory (signed product, lower 32 bits kept) ; 0x413a67-0x413a7d
            u32[counts + sx8(i8[building + 0x5]) * 4] += 1     # by family; finished or not, record in use or not ; 0x413a7f-0x413a83
        end
    }
    building = building + 0x114                              ; 0x413a86
}
frame pop esi; pop ebx; pop ebp; ret 8                       ; 0x413a92-0x413a95
```
