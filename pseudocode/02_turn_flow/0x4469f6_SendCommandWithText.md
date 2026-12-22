# 0x4469f6 SendCommandWithText
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4469f6 |
| Name | SendCommandWithText |
| Range | 0x4469f6-0x446aaa 180 sha256:c1f7e195cc06597d4ba54256fe449b06081d03c4726f196feff7b79f231e9305 |
| System | 2 |
| File | 02_turn_flow/0x4469f6_SendCommandWithText.md |
| Status | written |
| Build order | 22 |
| Tracker | 1562 |
| Rules |  |
| Arguments | stdcall ret 0x10; player:u32@[ebp+8] (player number the command is about: the sender of a chat text, the owner of a renamed unit; its low byte and lower 16 bits go into the capsule); command_type:u8@[ebp+0xc] (15 custom chat text from 0x445617, 18 unit name from 0x4463e1); item:u16@[ebp+0x10] (recipient mask for 15, unit number for 18); text:ptr@[ebp+0x14] (zero-ended text, at most 59 bytes are sent) |
| Returns | none (eax is left as 0x445300 or the last callee left it) |
| Reads | 0x47fa90:u32 busy bits (any bit set only writes a DEBUG.TXT line); 0x4dd928:u32 network game flag; 0x4dd918:u32 quit flag; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the player argument); 0x47fab4:u8 session of this game; 0x574964:ptr network library IsNetQueueEmpty; 0x574930:ptr network library ComService; 0x480557:text DEBUG.TXT line 'Text message being sent while dont process flag set.'; 0x48058c:text 'BroadcastText' (passed to 0x445300); the text |
| Writes | a 0x54-byte capsule on the stack: + 0 (u8 session), + 1 (u8 low byte of the player argument), + 2 (u8 0xfe), + 3 (u8 command type), + 8 (u32 size 0x52), + 0x10 (u16 player), + 0x12 (u16 item), + 0x14 (59 bytes of text, filled with 0), + 0x4f (u8 0); the capsule is sent through 0x445300; DEBUG.TXT through 0x430287; what the message pump 0x4411b8, ComService and 0x446b9e change while it waits |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x4411b8 WaitLoopMessagePump; indirect@0x446a30; 0x446b9e NetworkCapsuleQueueApplyNext; indirect@0x446a4e; 0x45f4c4; 0x445300 NetworkCapsuleSend |
| Called by | 0x445617 SendCustomChatText; 0x4463e1 SendUnitOrdersAndName |
| Data | none |
| Tests |  |

## What it does

In a network game only (0x4dd928), sends a command that carries a text to every machine: while the player argument is a computer player (type 3 or more) it waits for the network library's send queue to empty (running the message pump 0x4411b8, ComService and one received capsule 0x446b9e each pass, and giving up without sending if the program is closing, 0x4dd918), then builds a 0x52-byte capsule with the command type, the player, the item 16-bit value and up to 59 bytes of the text (always ending in a 0 byte) and sends it with 0x445300. If any busy bit of 0x47fa90 is set on entry it only writes a line to DEBUG.TXT and goes on.

## How it is used

Sends command 15, a custom chat text (from 0x445617, queued by the message queue 0x42b204 for message kind -2; receiver 0x4455f2), and command 18, a unit name (from 0x4463e1, after the order-field commands; receiver ReceiveUnitName 0x4463b1). It is the text form of the command sender 0x446945, with the same wait loop.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54 (room for one 0x54-byte capsule at local_0x54); push ebx ; 0x4469f6-0x4469fc
u32 player = argument 1     # the player the command is about (capsule + 0x10 and + 1) ; 0x4469fd
if u32[0x47fa90] busy bits != 0     # any busy bit set: a debug line only, the text is still sent ; 0x446a00-0x446a07
    DebugLogMessageWrite 0x430287(0x480557)     # DEBUG.TXT line 'Text message being sent while dont process flag set.' ; 0x446a09-0x446a0e
if u32[0x4dd928] network game flag == 0     # nothing is sent outside a network game ; 0x446a13-0x446a1a
    return     # to 0x446aa3                                        ; 0x446a1a
# the loop is tested first: the jump at 0x446a20 goes straight to the test
while sx8(i8[0x4ed50d + player * 0x25e]) >= 3 (signed) and (i32 queue_empty = call through u32[0x574964] IsNetQueueEmpty()) == 0     # player records + 1 player type: for a computer player (type 3 or more) it waits until the network library's send queue is empty ; 0x446a20, 0x446a3b-0x446a56
{
    if u32[0x4dd918] quit flag != 0     # the program is closing: nothing is sent ; 0x446a22-0x446a29
        return     # to 0x446aa3                                    ; 0x446a29
    WaitLoopMessagePump 0x4411b8()     # the message pump: handles the window messages waiting ; 0x446a2b
    call through u32[0x574930] ComService()     # network library service routine ; 0x446a30
    NetworkCapsuleQueueApplyNext 0x446b9e()     # applies one received capsule, if any ; 0x446a36
}
# build the capsule: u8 capsule[0x54] at local_0x54 (bytes + 4 to + 7 and + 0xc to + 0xf are left as the stack holds them)
u8 capsule[1] = trunc8(player)     # the player number itself, not the slot's network number (player record + 4) that 0x446945 puts here ; 0x446a58
u8 capsule[2] = 0xfe                                               ; 0x446a5b
u8 capsule[0] = u8[0x47fab4] session of this game                  ; 0x446a5f-0x446a64
u32 capsule[8] = 0x52     # capsule size in bytes                  ; 0x446a67
u8 capsule[3] = u8 argument 2 command type     # 15 custom chat text (0x445617), 18 unit name (0x4463e1) ; 0x446a6e-0x446a71
u16 capsule[0x10] = trunc16(player)                                ; 0x446a74
u16 capsule[0x12] = u16 argument 3 item     # recipient mask (15) or unit number (18) ; 0x446a78-0x446a7c
u8 capsule[0x4f] = 0     # the text always ends in a 0 byte        ; 0x446a80
strncpy 0x45f4c4(address of capsule[0x14], argument 4 text, 0x3b)     # copies at most 59 bytes of the text, the rest of the 59 filled with 0; cdecl ; 0x446a84-0x446a92
NetworkCapsuleSend 0x445300(0x48058c, address of capsule)     # sends the capsule to every machine; 0x48058c is the text 'BroadcastText' ; 0x446a95-0x446a9e
frame pop ebx; mov esp, ebp; pop ebp; ret 0x10     # eax is left as 0x445300 or the last callee left it ; 0x446aa3-0x446aa7
```
