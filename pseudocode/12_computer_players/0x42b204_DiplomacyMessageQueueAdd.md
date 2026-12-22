# 0x42b204 DiplomacyMessageQueueAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b204 |
| Name | DiplomacyMessageQueueAdd |
| Range | 0x42b204-0x42b357 339 sha256:1eb1d035c0049b1264fe7aa989d5c7e6b22c1a87a08b623d17149477693a0717 |
| System | 12 |
| File | 12_computer_players/0x42b204_DiplomacyMessageQueueAdd.md |
| Status | written |
| Build order | 22 |
| Tracker | 957 |
| Rules | F33.15 |
| Arguments | stdcall ret 0x1c; sender:i32@[ebp+8] (player number); recipients:u32@[ebp+0xc] (mask, bit per player); kind:i32@[ebp+0x10] (-2 custom chat text, -1 diplomatic notice, any other value a diplomacy clip situation); value_1:u32@[ebp+0x14] (the clip, the notice kind, or for kind -2 a pointer to the text); value_2:u32@[ebp+0x18]; value_3:u32@[ebp+0x1c]; value_4:u32@[ebp+0x20] (stored, never read) |
| Returns | none |
| Reads | 0x478eac:ptr write position, the next free entry; 0x478ea8:ptr read position, the oldest entry waiting; 0x4bf91c and 0x4bfdb4 (the addresses are used as numbers: the first entry and the end of the ring of 42 entries of 28 bytes); 0x4dd920:u32 local player; 0x47fab8:u32 host player; 0x4ed50d:i8 player records + 1 player type (0x25e-byte records from 0x4ed50c, by the sender; 3 or more = computer); the text at value_1 for kind -2 |
| Writes | 0x4bf91c-0x4bfdb4 message ring, the entry at the write position: + 0x0 (u32 sender), + 0x4 (u32 recipients mask), + 0x8 (i32 kind), + 0xc (u32 value_1, for kind -2 the pointer to the copy, 0 when the allocation failed), + 0x10, + 0x14, + 0x18 (u32 value_2 to value_4); 0x478eac:ptr write position (moved on by one entry, back to 0x4bf91c after the last); the new text buffer from 0x41f1a0 for kind -2 (the text with its ending zero byte) |
| Random | none |
| Calls | 0x446924 SendDiplomaticNotice; 0x45f3e4; 0x41f1a0 MemoryAllocationTableAllocate; 0x445617 SendCustomChatText; 0x4455d8 SendDiplomacyClipMessage |
| Called by | 0x4143c0 ComputerPlayerEnemyDrop; 0x41447d ComputerPlayerWarDeclare; 0x414575 ComputerPlayerWarOnNearWinnerDeclare; 0x415138 PsychoPsusieMessageReaction; 0x4153dd ComputerPlayerEventMessageReaction; 0x4155b6 ComputerPlayerDiplomaticTauntsSend; 0x415775 ComputerPlayerDiplomacyMessageReaction; 0x42b599 DiplomacyCannedMessageSend; 0x4455ad ReceiveDiplomacyClipMessage; 0x4455f2 ReceiveCustomChatText; 0x4468ef ReceiveDiplomaticNotice; 0x45d02e SendMessageDialogCommand |
| Data | none |
| Tests | T3-0x42b204-01 |

## What it does

Puts one diplomacy message (sender, recipients mask, kind and four values) at the write position of the 42-entry message ring 0x4bf91c, unless the ring is full (the next write position would be the read position), in which case the message is dropped and nothing else happens. When the sender is the local player, or this machine is the host and the sender a computer (player type 3 or more), it also sends the message to the other machines: command 16 (0x446924) for kind -1, command 15 (0x445617) for kind -2, command 14 (0x4455d8) for any other kind; for kind -2 the text is first copied into a buffer of its length + 1 bytes ('Custom Chat', 0x41f1a0) on every machine, and the entry keeps the copy.

## How it is used

The computer players queue their notices and clips with it (Drop an enemy 0x4143c0, Declare war 0x41447d, the personality routines), the local player's canned and custom messages come through DiplomacyCannedMessageSend 0x42b599 and 0x45d02e, and the receivers of commands 14, 15 and 16 (0x4455ad, 0x4455f2, 0x4468ef) queue the received message on their own machine; AllPlayersOrdersGive shows the entries one at a time through DiplomacyMessageQueueShowNext 0x42b384.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx; push esi; push edi ; 0x42b204-0x42b20a
i32 kind = argument 3     # -2 custom chat text, -1 diplomatic notice, any other value a diplomacy clip situation ; 0x42b20b
i32 sender = argument 1                                      ; 0x42b20e
u32 send_to_others = 0                                       ; 0x42b211
ptr next_write = u32[0x478eac] write_position + 0x1c     # the entry after the one about to be written ; 0x42b213-0x42b219
if next_write >= 0x4bfdb4 (unsigned), next_write = 0x4bf91c     # past the last of the 42 entries: back to entry 0 ; 0x42b21c-0x42b224
if next_write == u32[0x478ea8] read_position, return     # ring full: the message is dropped, and not sent to the other machines either ; 0x42b229-0x42b22f
u32[u32[0x478eac]] = sender     # entry + 0x0 ; 0x42b235-0x42b23b
u32[u32[0x478eac] + 0x4] = argument 2     # recipients mask ; 0x42b23d-0x42b246
u32[u32[0x478eac] + 0x8] = kind                              ; 0x42b249-0x42b24f
u32[u32[0x478eac] + 0xc] = argument 4     # first value (the clip, the notice kind, or the text for kind -2) ; 0x42b252-0x42b25b
u32[u32[0x478eac] + 0x10] = argument 5                       ; 0x42b25e-0x42b267
u32[u32[0x478eac] + 0x14] = argument 6                       ; 0x42b26a-0x42b273
u32[u32[0x478eac] + 0x18] = argument 7     # no message uses it ; 0x42b276-0x42b27f
if sender == u32[0x4dd920] local_player, or u32[0x4dd920] == u32[0x47fab8] host_player and sx8(i8[0x4ed50d + 0x25e x sender]) player_type >= 3 (signed), send_to_others = 1     # the local player's message, or the host passing on a computer's ; 0x42b282-0x42b2ab
if send_to_others != 0 and kind == -1                        ; 0x42b2b0-0x42b2b7
{
    SendDiplomaticNotice 0x446924(sender, argument 2, argument 4, argument 5, argument 6)     # command 16, diplomatic notice ; 0x42b2b9-0x42b2cb
}
else
{
    if kind == -2                                            ; 0x42b2cd-0x42b2d0
    {
        u32 text_length = call 0x45f3e4(argument 4)     # C runtime string length of the text; pop ecx removes the argument ; 0x42b2d2-0x42b2da
        ptr text_copy = MemoryAllocationTableAllocate 0x41f1a0(0x478ef3 'Custom Chat', text_length + 1)     # allocate a buffer of text_length + 1 bytes (0 when it fails) ; 0x42b2db-0x42b2e7
        if text_copy != 0                                    ; 0x42b2ea-0x42b2ee
        {
            ptr destination = text_copy; ptr source = argument 4 ; 0x42b2f0-0x42b2f3
            save sender and send_to_others on the stack       ; 0x42b2f6-0x42b2f7
            u32 byte_count = length of the text at source, counting its ending zero byte (repne scasb, ecx from -1) ; 0x42b2f8-0x42b303
            copy byte_count bytes from source to destination: byte_count / 4 32-bit words (shr, rounds down), then byte_count & 3 single bytes ; 0x42b305-0x42b317
            restore send_to_others and sender                 ; 0x42b319-0x42b31a
            if send_to_others != 0, SendCustomChatText 0x445617(sender, argument 2, text_copy)     # command 15, custom chat ; 0x42b31b-0x42b326
        }
        u32[u32[0x478eac] + 0xc] = text_copy     # the entry keeps the copy in place of the caller's text (0 when the allocation failed) ; 0x42b32b-0x42b336
    }
    else
    {
        if send_to_others != 0, SendDiplomacyClipMessage 0x4455d8(sender, argument 2, kind, argument 4)     # command 14, diplomacy clip ; 0x42b338-0x42b344
    }
}
u32[0x478eac] = next_write     # the entry is kept whether or not it was sent ; 0x42b349
frame pop edi; pop esi; pop ebx; pop ecx; pop ebp; ret 0x1c ; 0x42b34f-0x42b354
```
