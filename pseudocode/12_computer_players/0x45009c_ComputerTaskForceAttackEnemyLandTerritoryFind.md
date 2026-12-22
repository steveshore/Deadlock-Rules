# 0x45009c ComputerTaskForceAttackEnemyLandTerritoryFind
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45009c |
| Name | ComputerTaskForceAttackEnemyLandTerritoryFind |
| Range | 0x45009c-0x4500ff 99 sha256:6c358356a5ba553baea152976c81c7ae95058806b9bb2f5745812f99705ab1ce |
| System | 12 |
| File | 12_computer_players/0x45009c_ComputerTaskForceAttackEnemyLandTerritoryFind.md |
| Status | written |
| Build order | 0 |
| Tracker | 1777 |
| Rules | F33.15 |
| Arguments | stdcall ret 8; enemy:i32@[ebp+8] (enemy player, task force + 8); player:i32@[ebp+0xc] (the task force's own player, task force + 0xa) |
| Returns | ptr@eax the first territory (in territory order) that is land, owned by the enemy and on a continent where the player's level is 6 or more; else the first land territory of the enemy; else 0 |
| Reads | 0x4f2aec:territory 1 record, the loop start; 0x47fb68:i16 territory count; 0x4f241e:territory records, 0x6ce bytes each (the address is used as a number, for the end of the loop: record count inclusive); territory + 0x20 (i8 owner), + 0x21 (u8 terrain, 0 = ocean), + 0x22 (i8 continent); 0x4b8f90:i32 continent records + 0x18 level per player (0x4b8f78 + 0x14e x continent + 0x18 + 4 x player) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x450a29 ComputerTaskForceAttackFallbackDestinationSet |
| Data | none |
| Tests | T3-0x45009c-01 |

## What it does

Picks a target for an Attack or Ghosts task force with none: over territories 1 to the territory count, the first land territory of the enemy on a continent where the player's continent level is 6 or 7 (a City Center or Housing there), else the first land territory of the enemy, else 0.

## How it is used

Called by 0x450a29, the no-target step of 0x450d1b, which stores the result as the destination (+ 0x10) and, when the continent level there is below 6 and the player owns no Sea Transport (0x45054e), wants a transport.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x45009c-0x4500a0
i32 player = argument 2     # the task force's own player (task force + 0xa) ; 0x4500a1
i32 enemy = argument 1     # the task force's enemy (task force + 8) ; 0x4500a4
ptr first_found = 0     # first enemy land territory met, whatever its continent level ; 0x4500a7
ptr territory = 0x4f2aec     # territory 1 record             ; 0x4500a9
while territory <= 0x4f241e + sx16(i16[0x47fb68]) * 0x6ce (unsigned)     # through the last territory, the count inclusive; tested first (jmp at 0x4500ae) ; 0x4500ae, 0x4500e0-0x4500f5
{
    if u8[territory + 0x21] != 0 and sx8(i8[territory + 0x20]) == enemy     # land (terrain not 0) and owned by the enemy ; 0x4500b0-0x4500bc
        i32 continent = sx8(i8[territory + 0x22])                ; 0x4500be
        if i32[0x4b8f90 + continent * 0x14e + player * 4] >= 6 (signed)     # continent record + 0x18 + 4 x player: level 6 or 7, City Center or Housing ; 0x4500c2-0x4500cf
            return territory     # jumps to the frame exit with it in eax ; 0x4500d3
        end
        if first_found == 0, first_found = territory             ; 0x4500d5-0x4500d9
    end
    territory = territory + 0x6ce                                ; 0x4500db
}
return first_found     # 0 when the enemy holds no land territory ; 0x4500f7
frame pop esi; pop ebx; pop ebp; ret 8                           ; 0x4500f9-0x4500fc
```
