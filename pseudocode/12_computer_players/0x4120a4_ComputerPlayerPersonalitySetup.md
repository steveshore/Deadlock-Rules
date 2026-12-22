# 0x4120a4 ComputerPlayerPersonalitySetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4120a4 |
| Name | ComputerPlayerPersonalitySetup |
| Range | 0x4120a4-0x41214f 171 sha256:328dd1937b94b2c5b3fd1a92195b13567cad0a0d05858e3c0f611d4ca927c4eb |
| System | 12 |
| File | 12_computer_players/0x4120a4_ComputerPlayerPersonalitySetup.md |
| Status | written |
| Build order | 0 |
| Tracker | 471 |
| Rules | F33.16 |
| Arguments | stdcall ret 4; player:i32@[ebp+8] (player number, slot 0 to 6) |
| Returns | none |
| Reads | 0x4ed50c:player records, 0x25e bytes each (address used as a number); player + 0x1 (i8 player type); 0x470ac8:personality table by type, 24 bytes each (0x470ac8 + 24 x type; types 3 to 7 are the table 0x470b10), 6 x 32-bit: name, setup, per-turn, clip reply, custom message, message reaction routines; player + 0x46 (ptr setup routine, after the copy) |
| Writes | player + 0x42 to + 0x59 (6 x 32-bit personality record copy); player + 0x5a to + 0x25d (six minister slots of 0x56 bytes, cleared); slot + 0x0 (u8 position 0 to 5); slot + 0x2, + 0x6, + 0xa (ptr score, orders and follow-up routines, all 0x4121f9); 0x4b53bc:i32 power share waiting minister slot (-1 none) |
| Random | none |
| Calls | 0x45f34c; indirect@0x412146 |
| Called by | 0x410510 ComputerPlayerNetworkLoadUnclaimedColoniesTake; 0x41214f ComputerPlayerGameVariablesReset; 0x414f00 ComputerPlayerPersonalityChange; 0x43817a SaveFileComputerPlayersBlockRead; 0x438579 SavedGameFileRead; 0x441680 NewGamePlayersAndWorldSetup |
| Data | computer_players.json#tables.personalities |
| Tests | T3-0x4120a4-01 |

## What it does

For a computer player (type 3 or more; anything else returns at once) copies the 24-byte personality record of its type (0x470ac8 + 24 x type) to player + 0x42, clears the six minister slots (player + 0x5a, 0x204 bytes), sets each slot's position to its index and its three routines to the empty routine 0x4121f9, sets 0x4b53bc to -1, then calls the personality's setup routine (copy at player + 0x46) with the player number.

## How it is used

Run at a new game (0x441680), after a saved game is read (0x438579 for slots 0 to 6, and 0x43817a for a human slot made a computer), at the end of a network load (0x410510), by the personality change 0x414f00 and by the reset loop 0x41214f. This routine draws nothing itself; any draws are the called setup routine's (for example Techademus's 1 in 2 research-list roll, .364794).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x4120a4-0x4120a8
i32 player_number = argument 1                                   ; 0x4120a9
ptr player = 0x4ed50c + player_number * 0x25e     # 0x4ed50c player records, 0x25e bytes each, slots 0 to 6; signed multiply, lower 32 bits kept ; 0x4120ac-0x4120b2
if sx8(i8[player + 0x1]) >= 3 (signed)     # player type 3 or more: a computer; types -1 (unclaimed), 0 (none), 1 and 2 (human) go straight to the frame exit ; 0x4120b8-0x4120bf
    ptr personality = 0x470ac8 + sx8(i8[player + 0x1]) * 24     # 0x470ac8 + 24 x type: the personality table 0x470b10 by type 3 to 7; no upper bound is checked ; 0x4120c5-0x4120cf
    u32[player + 0x42] = u32[personality + 0x0]     # name pointer   ; 0x4120d5-0x4120d7
    u32[player + 0x46] = u32[personality + 0x4]     # setup routine  ; 0x4120da-0x4120dd
    u32[player + 0x4a] = u32[personality + 0x8]     # per-turn routine ; 0x4120e0-0x4120e3
    u32[player + 0x4e] = u32[personality + 0xc]     # clip reply routine ; 0x4120e6-0x4120e9
    u32[player + 0x52] = u32[personality + 0x10]     # custom message routine ; 0x4120ec-0x4120ef
    u32[player + 0x56] = u32[personality + 0x14]     # message reaction routine ; 0x4120f2-0x4120f5
    call 0x45f34c(player + 0x5a, 0, 0x204)     # memset: clear the six minister slots, 6 x 0x56 bytes ; 0x4120f8-0x412108
    i32 slot_index = 0                                               ; 0x41210b
    while slot_index < 6 (signed)     # tested at the end of each pass; the first pass always runs ; 0x41210d
        u8[player + 0x5a + slot_index * 0x56 + 0x0] = trunc8(slot_index)     # slot position; signed multiply by 0x2b, then x 2 ; 0x41210d-0x412110
        u32[player + 0x5a + slot_index * 0x56 + 0x2] = 0x4121f9     # score routine: ComputerPlayerMinisterSlotRoutineEmpty ; 0x412114-0x412117
        u32[player + 0x5a + slot_index * 0x56 + 0x6] = 0x4121f9     # orders routine: the same empty routine ; 0x41211f-0x412122
        u32[player + 0x5a + slot_index * 0x56 + 0xa] = 0x4121f9     # follow-up routine: the same empty routine ; 0x41212a-0x41212d
        slot_index = slot_index + 1                                  ; 0x412135
    end     # loop test slot_index < 6 (signed)                      ; 0x412136-0x412139
    u32[0x4b53bc] power_share_waiting_minister = -1     # 0x4b53bc: the minister slot the power share left waiting, -1 none ; 0x41213b
    call through u32[player + 0x46](player_number)     # the personality's setup routine (Senator Bob 0x4115ba, William the Cool 0x4117b0, Psycho Psusie 0x411c9d, Techademus 0x411ea8, Spyder the Spoiler 0x411ce8); its result is not used ; 0x412145-0x412146
end
frame pop esi; pop ebx; pop ebp; ret 4                     ; 0x412149-0x41214c
```
