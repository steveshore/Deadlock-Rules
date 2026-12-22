# 0x43817a SaveFileComputerPlayersBlockRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43817a |
| Name | SaveFileComputerPlayersBlockRead |
| Range | 0x43817a-0x438340 454 sha256:79d373f288e683bee2bec4c06b45eae9e1d29623eeb21bebbe2bf9de77a58ce2 |
| System | 16 |
| File | 16_files/0x43817a_SaveFileComputerPlayersBlockRead.md |
| Status | written |
| Build order | 3 |
| Tracker | 1203 |
| Rules | F37.1; Appendix Save file layout; F33.16 |
| Arguments | stdcall ret 8; file:u32@[ebp+8] (handle of the open save file); load_game:u32@[ebp+0xc] (1 from Load Game 0x4387fc: set the player types; 0 from the network rejoin load at 0x410578: leave them) |
| Returns | i32@eax 1 when the three pieces were read, 0 when a ReadFile call failed (the routine stops at the first failure) |
| Reads | the save file (through ReadFile); 0x4dd920:u32 local player; 0x4dd928:u32 network game flag; 0x4ed50c+0x1:i8 player type, player records of 0x25e bytes (0x4ed50c the address is used as a number); 0x4b6928 task-force member 16-bit values, record + 0x24 + 2 x member (i16: unit number above 0, 0 empty, below 0 a class still wanted; 7 x 8 records of 0x84 bytes, 0x420 per player) |
| Writes | 0x4b6904 task-force records, 0x1ce0 bytes from the file (the address is used as a number); 0x4b5330 enemy masks, 0x1c bytes from the file (the address is used as a number); 0x4b526c attack odds, 0xc4 bytes from the file (the address is used as a number); 0x4b56fc:u32 opening-script flags, 7, cleared to 0 (fill 0x45f34c, and again per converted slot); 0x4b6948 task-force member unit pointers, record + 0x44 + 4 x member (u32: UnitFindByNumber of the value when the value is above 0, else 0); with load_game not 0: 0x4ed50c+0x1:u8 player type (the local slot 1, other slots of type 1 or 2 a computer personality 3 to 7), 0x4dd920:u32 local player (the same value again), 0x47fa78:ptr local player record, 0x47fab8:u32 host player (the local player); task-force destinations +0x10 back to pointers (0x43806e); a local u32 bytes read (not checked) |
| Random | first generator xN @0x438263 loop |
| Calls | 0x465827; 0x45f34c; 0x440696 FirstGeneratorNext; 0x4120a4 ComputerPlayerPersonalitySetup; 0x4454cd UnitFindByNumber; 0x43806e TaskForceDestinationsToPointers |
| Called by | 0x438579 SavedGameFileRead |
| Data | none |
| Tests |  |

## What it does

Reads block 12 of the save file (Appendix .522741): the task forces, enemy masks and attack odds, then clears the 7 opening-script flags. On Load Game (load_game not 0) the local player's slot becomes type 1 and the host, and outside a network game every other slot of type 1 or 2 becomes a computer with personality 3 + (random number 0 to 32,767 mod 5), set up afresh by 0x4120a4; then each task-force member's unit pointer is rebuilt from its 16-bit value (16-bit value above 0: 0x4454cd, else 0) and the destinations are turned back into pointers (0x43806e).

## How it is used

Called by the load 0x438579 as the last block reader, with the load's flag (Load Game 1, network rejoin 0). Draw order: one FirstGeneratorNext per converted slot in slot order 0 to 6, each followed by that slot's setup 0x4120a4, whose personality setup draws too, so those draws fall between the slots' own draws: Senator Bob 0x4115ba draws once (bit 0, 0x4115f8) and, when it is 0, calls 0x417774; Techademus 0x411ea8 draws once (0x411eba) and calls 0x417774; William the Cool, Psycho Psusie and Spyder the Spoiler call 0x417774 only; 0x417774 draws once (mod 12, 0x4177a9) when the race is 0 to 6; 0x412de5 draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx (room for bytes_read); push ebx; push esi; push edi ; 0x43817a-0x438180
u32 file = argument 1     # handle of the open save file ; 0x438181
ptr player_records = 0x4ed50c     # player records, 0x25e bytes each, slots 0 to 6 ; 0x438184
i32 ok = ReadFile 0x465827(file, 0x4b6904, 0x1ce0, address of u32 bytes_read (local_0x4), 0)     # 0x4b6904 task forces, 7 players x 8 records of 0x84 bytes; bytes_read is not checked ; 0x438189-0x43819a
if ok == 0                                                   ; 0x43819f-0x4381a1
{
    return 0                                                 ; 0x4381a3-0x4381a5
}
ok = ReadFile 0x465827(file, 0x4b5330, 0x1c, address of bytes_read, 0)     # 0x4b5330 enemy masks, one 32-bit mask per player ; 0x4381aa-0x4381b8
if ok == 0                                                   ; 0x4381bd-0x4381bf
{
    return 0                                                 ; 0x4381c1-0x4381c3
}
ok = ReadFile 0x465827(file, 0x4b526c, 0xc4, address of bytes_read, 0)     # 0x4b526c attack odds, 7 x 7 32-bit numbers at 28 x player + 4 x enemy ; 0x4381c8-0x4381d9
if ok == 0                                                   ; 0x4381de-0x4381e0
{
    return 0                                                 ; 0x4381e2-0x4381e4
}
call 0x45f34c(0x4b56fc, 0, 0x1c)     # C runtime fill: clears the 7 opening-script flags 0x4b56fc (a running opening script is not saved); the caller removes the 3 arguments ; 0x4381e9-0x4381f7
if argument 2 != 0     # 1 from Load Game 0x4387fc, 0 from the network rejoin load ; 0x4381fa-0x4381fe
{
    i32 slot = 0                                             ; 0x438204
    while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43828d-0x438291
    {
        ptr record = player_records + slot * 0x25e     # the exe works it out again before each use, as slot * 0x12f * 2; imul keeps the lower 32 bits ; 0x43820e, 0x43823c, 0x43824a, 0x438274
        if slot == u32[0x4dd920]     # 0x4dd920 local player (from the game header) ; 0x438206-0x43820c
        {
            u8[record + 0x1] = 1     # player type 1: the local human ; 0x43820e-0x438214
            u32[0x4dd920] = slot     # the same value again ; 0x438219
            u32[0x47fa78] = player_records + u32[0x4dd920] * 0x25e     # local player record; imul keeps the lower 32 bits ; 0x43821f-0x43822b
            u32[0x47fab8] = u32[0x4dd920]     # host player: the local player ; 0x438230-0x438235
        }
        else if sx8(i8[record + 0x1]) == 1 or sx8(i8[record + 0x1]) == 2     # a human slot (1 local human, 2 remote human); the first test is dec then je ; 0x43823a-0x438258
        {
            if u32[0x4dd928] == 0     # 0x4dd928 network game flag: always 0 here, the load's reset 0x44195c(1) cleared it ; 0x43825a-0x438261
            {
                u32 draw = FirstGeneratorNext 0x440696()     # 0 to 32,767 ; 0x438263
                u8[record + 0x1] = trunc8(draw % 5) + 3     # div by 5 unsigned, the remainder kept: computer personality 3 to 7 ; 0x438268-0x43827a
                call 0x4120a4(slot)     # sets the slot's computer player up afresh for its personality (stdcall ret 4) ; 0x43827e-0x43827f
                u32[0x4b56fc + slot * 4] = 0     # opening-script flag: clears the 1 that the setup just called stored for a race 0 to 6 (0x417774 at 0x41779e, or Senator Bob's own script at 0x41162c); the load sets it again when it runs 0x4120a4 for slots 0 to 6 (0x4387a1) ; 0x438284-0x438286
            }
        }
        slot = slot + 1                                      ; 0x43828d
    }
}
# rebuild each task-force member's unit pointer (+0x44 + 4 x member) from its 16-bit value (+0x24 + 2 x member)
i32 player = 0                                               ; 0x438297
while player < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x438324-0x438328
{
    i32 force = 0                                            ; 0x438299
    while force < 8 (signed)     # tested at the end of each pass; the first pass always runs ; 0x43831a-0x43831e
    {
        i32 member = 0                                       ; 0x43829b
        while member < 16 (signed)     # tested at the end of each pass; the first pass always runs ; 0x438314-0x438318
        {
            # the record address 0x4b6904 + player * 0x420 + force * 0x84 is worked out again in full before each read and write: (force << 5) + force = 33 32-bit steps of 4 bytes, and player * 0x84 * 8; imul keeps the lower 32 bits
            ptr member_word = 0x4b6928 + player * 0x420 + force * 0x84 + member * 2     # 0x4b6928 = task forces + 0x24, member 16-bit values ; 0x43829d-0x4382b1
            ptr member_pointer = 0x4b6948 + player * 0x420 + force * 0x84 + member * 4     # 0x4b6948 = task forces + 0x44, member unit pointers; the exe works it out only before each write ; 0x4382dc-0x4382f0, 0x4382f8-0x43830c
            if i16[member_word] > 0 (signed)     # a unit's number; 0 empty, below 0 a class still wanted ; 0x4382b4-0x4382b9
            {
                ptr member_unit = UnitFindByNumber 0x4454cd(sx16(i16[member_word]))     # 0 when no unit has that number; the address is worked out again before the read ; 0x4382bb-0x4382d7
                u32[member_pointer] = member_unit     # the address is worked out again before the write ; 0x4382dc-0x4382f6
            }
            else
            {
                u32[member_pointer] = 0                      ; 0x4382f8-0x438311
            }
            member = member + 1                              ; 0x438314
        }
        force = force + 1                                    ; 0x43831a
    }
    player = player + 1                                      ; 0x438324
}
TaskForceDestinationsToPointers 0x43806e()                  ; 0x43832e
return 1                                                     ; 0x438333
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 8     ; 0x438338-0x43833d
```
