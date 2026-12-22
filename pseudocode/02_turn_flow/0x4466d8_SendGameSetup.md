# 0x4466d8 SendGameSetup
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4466d8 |
| Name | SendGameSetup |
| Range | 0x4466d8-0x44681e 326 sha256:11fea912f111b0aa7e8e4b994d1194c182bb0324a5a2b3e961a8bdb0d2a45a22 |
| System | 2 |
| File | 02_turn_flow/0x4466d8_SendGameSetup.md |
| Status | written |
| Build order | 1 |
| Tracker | 1554 |
| Rules |  + F29.3 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47fab4:u8 session of this game (low byte); 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, slots 0 to 6); 0x4ed50e:u8 player records + 2 race; 0x4ed510:u8 player records + 4 network number (low byte); 0x47fb60-0x47fb74 world settings block (20 bytes; 0x47fb60 passed as the source address); 0x4ed504:u32 game seed; 0x47fb5c:u16 computer flags; 0x47fb7c:u16 Auto End seconds; 0x47fb84:u16 Last Player seconds; 0x47fb48:u8 player count (low byte, sent) and u32 (loop limit); 0x47fb4c:u8 City Centers to win; 0x47fb58:u8 computer skill level; 0x47fb50:u8 Random Events option; 0x47fb78:u8 Auto End timer on; 0x47fb80:u8 Last Player timer on; 0x47fb88:u8 racial abilities option; 0x47fb54:u8 Fast Production option; 0x479338:u32 version limits routine (0x42fdf4 full version); 0x4b4cac:u32 MPLAYER mode |
| Writes | local message of 0x52 bytes (ebp - 0x54): + 0 session, + 1 0xff, + 2 destination, + 3 command 12, + 8 size 0x52, + 0x10 game seed, + 0x14, + 0x16, + 0x18 16-bit values, + 0x1a player number, + 0x1b to + 0x21 races, + 0x22 to + 0x28 player types, + 0x29 to + 0x31 option bytes, + 0x32 to + 0x45 world settings block; 0x4dd928:u32 network game flag (1) |
| Random | none |
| Calls | 0x45f2dc; 0x445300 NetworkCapsuleSend |
| Called by | 0x43d9b2 SetupStateTwelveHostNetworkGame |
| Data | none |
| Tests |  |

## What it does

Host side of command 12: builds one game setup message (session, every slot's type and race, the game seed, the Game Options values, the 20-byte world settings block and whether this computer runs the full version) and sends it once to each remote human slot (type 2) below the player count, with that slot's number at + 0x1a as the receiver's own player number; then sets the network game flag. Type 2 is sent as 1; the destination byte + 2 is the slot's network number with MPLAYER, else a count of the remote humans sent to so far (0, 1, 2 ...).

## How it is used

Called by setup state 12 0x43d9b2 (0x43dd35) when the host's waiting box returns 1; the receiver on each joined computer is ReceiveGameSetup 0x44653c.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54; push ebx; push esi; push edi ; 0x4466d8-0x4466e0
ptr message = address of local_0x54     # 0x52-byte command 12 message built on the stack ; 0x4466e1
u8[message + 0] = u8[0x47fab4] session_of_this_game              ; 0x4466e4-0x4466e9
u8[message + 1] = 0xff     # sender byte                         ; 0x4466eb
u8[message + 3] = 0xc     # command 12, game setup               ; 0x4466ef
u32[message + 8] = 0x52     # message size                       ; 0x4466f3
i32 slot = 0                                                     ; 0x4466fa
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x44672a-0x44672d
    i32 type = sx8(i8[0x4ed50d + slot * 0x25e])     # player record + 1 player type ; 0x4466fc-0x446702
    if type == 2, type = 1     # a remote human is sent as type 1 ; 0x44670a-0x44670f
    u8[message + 0x22 + slot] = trunc8(type)                     ; 0x446714
    u8[message + 0x1b + slot] = u8[0x4ed50e + slot * 0x25e]     # player record + 2 race ; 0x446718-0x446725
    slot = slot + 1                                              ; 0x446729
end
call 0x45f2dc(message + 0x32, 0x47fb60, 0x14)     # C runtime memcpy: the 20-byte world settings block ; 0x44672f-0x44673f
u32[message + 0x10] = u32[0x4ed504] game_seed                    ; 0x446742-0x446747
u16[message + 0x14] = u16[0x47fb5c] computer_flags               ; 0x44674a-0x446750
u16[message + 0x16] = u16[0x47fb7c] auto_end_seconds             ; 0x446754-0x44675a
u16[message + 0x18] = u16[0x47fb84] last_player_seconds          ; 0x44675e-0x446764
u8[message + 0x29] = u8[0x47fb48] player_count                   ; 0x446768-0x44676d
u8[message + 0x2a] = u8[0x47fb4c] city_centers_to_win            ; 0x446770-0x446775
u8[message + 0x2b] = u8[0x47fb58] computer_skill_level           ; 0x446778-0x44677d
u8[message + 0x2c] = u8[0x47fb50] random_events_option           ; 0x446780-0x446785
u8[message + 0x2f] = u8[0x47fb78] auto_end_timer_on              ; 0x446788-0x44678d
u8[message + 0x30] = u8[0x47fb80] last_player_timer_on           ; 0x446790-0x446795
u8[message + 0x2d] = u8[0x47fb88] racial_abilities_option        ; 0x446798-0x44679d
u8[message + 0x2e] = u8[0x47fb54] fast_production_option         ; 0x4467a0-0x4467a5
u8[message + 0x31] = (u32[0x479338] version_limits_routine == 0x42fdf4) ? 1 : 0     # this computer runs the full version ; 0x4467a8-0x4467b9
i32 remote_count = 0     # remote human slots sent to so far     ; 0x4467bc
slot = 0                                                         ; 0x4467be
while slot < i32[0x47fb48] player_count (signed)     # tested at the top: the jump goes to the test first ; 0x4467c0, 0x446805-0x44680b
    if sx8(i8[0x4ed50d + slot * 0x25e]) == 2     # a remote human ; 0x4467c2-0x4467d3
        if u32[0x4b4cac] mplayer_mode != 0                       ; 0x4467d5-0x4467dc
            u8[message + 2] = u8[0x4ed510 + slot * 0x25e]     # destination: player record + 4 network number (low byte) ; 0x4467de-0x4467ee
        else
            u8[message + 2] = trunc8(remote_count)     # destination: 0, 1, 2 ... in slot order ; 0x4467f0-0x4467f2
            remote_count = remote_count + 1                      ; 0x4467f5
        end
        u8[message + 0x1a] = trunc8(slot)     # the player number the receiver takes as its own ; 0x4467f6
        NetworkCapsuleSend 0x445300(0x480538, message)     # sends the message through NetSendCapsule; 'SendSlaveInfo' is a debug name it does not use ; 0x4467f9-0x4467ff
    end
    slot = slot + 1                                              ; 0x446804
end
u32[0x4dd928] network_game_flag = 1                              ; 0x44680d
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret      ; 0x446817-0x44681d
```
