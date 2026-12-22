# 0x4395c0 WorldUnassignedBlocksToTerritoryZero
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4395c0 |
| Name | WorldUnassignedBlocksToTerritoryZero |
| Range | 0x4395c0-0x43965c 156 sha256:258ec62e77deb14cfbdf15f5fde2380bd5f27a8348b794eb0b5bfec5bfd796bd |
| System | 1 |
| File | 01_setup_world/0x4395c0_WorldUnassignedBlocksToTerritoryZero.md |
| Status | written |
| Build order | 4 |
| Tracker | 1225 |
| Rules | F18.2 |
| Arguments | cdecl; none |
| Returns | none (eax is left as 112, or the quit result that is not 0; the caller 0x439737 does not read it) |
| Reads | 0x47fb60:u32 world seed 1 (also the base of the world settings read below); 0x47fb60+0x4:u32 world seed 2; 0x47fb60+0xa:i8 world width in blocks; 0x47fb60+0xb:i8 world height in blocks; 0x4ee5a0:u16 world cell + 2 territory number (0x4ee59e + 400 x row + 10 x column; 0xffff free) |
| Writes | 0x4ee5a0:u16 world cell + 2 territory number (each free block of the 40 x 40 grid set to 0); 0x4f249c:u8 territory record + 0x7e world cell count (records 0 to 111, 0x4f241e + 0x6ce x number, set to 0) |
| Random | none |
| Calls | 0x438944 WorldBuildMessagePumpAndQuitCheck; 0x461e8c; 0x430287 DebugLogMessageWrite |
| Called by | 0x439737 WorldBuild |
| Data | none |
| Tests |  |

## What it does

Clean-up step of the world build (F18.2): goes over all 40 x 40 blocks row by row; a free block (territory number 0xffff) inside the map writes the line "Unassigned tile at (x, y)" with both world seeds to DEBUG.TXT (0x430287), and every free block, inside or outside the map, is given to territory 0. Then it sets the world cell count (+0x7e) of territory records 0 to 111 to 0; at the start of each row it checks for quitting (0x438944) and returns at once when quitting.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x80; push ebx; push esi; push edi ; 0x4395c0-0x4395c8
ptr world_settings = 0x47fb60     # +0 world seed 1, +4 world seed 2, +0xa width, +0xb height ; 0x4395c9
i32 y = 0     # block row                                        ; 0x4395ce
while y < 40 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43963a-0x43963d
    if WorldBuildMessagePumpAndQuitCheck 0x438944() != 0, return     # quitting: to the frame exit, the block counts are not cleared; eax (not 0) is read by no caller ; 0x4395d0-0x4395d7
    i32 x = 0     # block column                                 ; 0x4395d9
    while x < 40 (signed)     # tested at the end of each pass; the first pass always runs ; 0x439634-0x439637
        if u16[0x4ee5a0 + y * 400 + x * 10] == 0xffff     # world cell + 2 territory number: the block is free ; 0x4395db-0x4395ed
            if y < sx8(i8[world_settings + 0xb]) (signed) and x < sx8(i8[world_settings + 0xa]) (signed)     # inside the map ; 0x4395ef-0x4395fd
                call 0x461e8c(address of local_0x80, 0x47d4dc "Unassigned tile at (%d, %d)\nWorldSeed1 = %lX\nWorldSeed2 = %lX", x, y, u32[world_settings], u32[world_settings + 4])     # C runtime sprintf into the 128-byte local text ; 0x4395ff-0x439614
                DebugLogMessageWrite 0x430287(address of local_0x80)     # write the text as a DEBUG.TXT line ; 0x439617-0x43961b
            end
            u16[0x4ee5a0 + y * 400 + x * 10] = 0     # the block goes to territory 0 ; 0x439620-0x43962d
        end
        x = x + 1                                                ; 0x439633
    end
    y = y + 1                                                    ; 0x439639
end
i32 record = 0                                                   ; 0x43963f
while record < 112 (signed)     # tested at the end of each pass; the first pass always runs ; 0x439650-0x439653
    u8[0x4f249c + record * 0x6ce] = 0     # territory record + 0x7e block count ; 0x439641-0x439647
    record = record + 1                                          ; 0x43964f
end
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret     ; 0x439655-0x43965b
```
