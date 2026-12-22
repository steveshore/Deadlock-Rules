# 0x41b78c WarMinisterUnitNeedsByContinent
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x41b78c |
| Name | WarMinisterUnitNeedsByContinent |
| Range | 0x41b78c-0x41b864 216 sha256:04dc6db2818764ffe6f78754ebdfb001f6fc7f42e127a5b5fd1278e52af36258 |
| System | 12 |
| File | 12_computer_players/0x41b78c_WarMinisterUnitNeedsByContinent.md |
| Status | written |
| Build order | 1 |
| Tracker | 626 |
| Rules | F33.15 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number) |
| Returns | none |
| Reads | 0x4b6904:task-force records, 0x420 bytes per player, 8 records of 0x84 bytes (the address is used as a number); 0x4b6d24:end of player 0's task forces, + 0x420 x player (the address is used as a number, the loop end); task_force + 0 (u32 kind, 9 Ghosts), + 0x10 (ptr destination territory, 0 for none), + 0x24 + 2 x member (i16 member values, 16: -class for a unit still wanted); destination + 0x22 (i8 continent); 0x4b59ee:u16, 0x4b5cac:u16 and 0x4b59ec:u16 (read by the increments) |
| Writes | 0x4b59ec-0x4b5cc2:u16 War minister's unit needs, 33 rows of 11 classes (row = continent 0 to 31, row 32 = the whole colony; 16-bit value at 0x4b59ec + 22 x row + 2 x class), cleared then counted; 0x4b59ee:u16 class 1 (infantry) column, + 22 x row; 0x4b5cac:u16 row 32 (the whole colony) by class |
| Random | none |
| Calls | 0x45f34c; 0x455c5c SpyMissionAllowedForPlayerAndUnitType |
| Called by | 0x41b97b WarMinisterScore |
| Data | units.csv |
| Tests |  |

## What it does

Clears the War minister's unit needs 0x4b59ec (33 rows x 11 classes of 16-bit counts) and adds 1 for each member value of the player's 8 task forces that asks for a unit (-class): in the row of the destination territory's continent, or in row 32 (the whole colony) when the task force has no destination or the class is 9 (warhead). A Ghosts task force's request for a Scout (class 7) counts as infantry (class 1, in the destination's row or row 32) when the player's Laser Squad may spy (0x455c5c with type 1) (F33.15 .316959).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x41b78c-0x41b791
i32 player = argument 1                                          ; 0x41b792
call 0x45f34c(0x4b59ec, 0, 0x2d6)     # C runtime memset: clear the War minister's unit needs, 33 rows x 11 classes of 16-bit counts; cdecl ; 0x41b795-0x41b7a6
ptr task_force = player * 0x420 + 0x4b6904     # first of the player's 8 task-force records (0x84 bytes each); the product keeps its lower 32 bits ; 0x41b7a9-0x41b7af
while task_force < player * 0x420 + 0x4b6d24 (unsigned)     # end of the player's task forces; the jump goes to the test first ; 0x41b7b5, 0x41b849-0x41b857
    i32 member = 0                                               ; 0x41b7ba
    while member < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41b83a-0x41b83d
        if i16[task_force + 0x24 + member * 2] < 0 (signed)     # member 16-bit value: -class for a unit still wanted ; 0x41b7bc-0x41b7c2
            if u32[task_force + 0] == 9 and i16[task_force + 0x24 + member * 2] == -7 and SpyMissionAllowedForPlayerAndUnitType 0x455c5c(player, 1) != 0     # a Ghosts task force wants a Scout (class 7) and the player's Laser Squad (type 1, infantry) may spy ; 0x41b7c4-0x41b7db
                if u32[task_force + 0x10] != 0     # has a destination territory ; 0x41b7dd-0x41b7e1
                    i32 continent = sx8(i8[u32[task_force + 0x10] + 0x22])     # the destination territory's continent ; 0x41b7e3-0x41b7ea
                else
                    i32 continent = 32     # the whole colony ; 0x41b7ec
                end
                u16[0x4b59ee + continent * 22] = trunc16(u16[0x4b59ee + continent * 22] + 1)     # needs[continent][1]: counted as infantry; the product keeps its lower 32 bits ; 0x41b7f1-0x41b7fc
            else
                if u32[task_force + 0x10] == 0 or i16[task_force + 0x24 + member * 2] == -9     # no destination, or a warhead (class 9) ; 0x41b7fe-0x41b80a
                    i32 unit_class = 0 - sx16(i16[task_force + 0x24 + member * 2]) ; 0x41b80c-0x41b811
                    u16[0x4b5cac + unit_class * 2] = trunc16(u16[0x4b5cac + unit_class * 2] + 1)     # needs[32][class]: the whole colony ; 0x41b813-0x41b81b
                else
                    i32 unit_class = 0 - sx16(i16[task_force + 0x24 + member * 2]) ; 0x41b81d-0x41b822
                    ptr needs_row = sx8(i8[u32[task_force + 0x10] + 0x22]) * 11 * 2 + 0x4b59ec     # row of the destination territory's continent; the product keeps its lower 32 bits ; 0x41b824-0x41b82e
                    u16[needs_row + unit_class * 2] = trunc16(u16[needs_row + unit_class * 2] + 1) ; 0x41b835
                end
            end
        end
        member = member + 1                                      ; 0x41b839
    end
    task_force = task_force + 0x84                               ; 0x41b843
end
frame pop edi; pop esi; pop ebx; pop ebp; ret 4                  ; 0x41b85d-0x41b861
```
