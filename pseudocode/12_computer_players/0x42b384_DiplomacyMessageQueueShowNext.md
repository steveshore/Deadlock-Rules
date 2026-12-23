# 0x42b384 DiplomacyMessageQueueShowNext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b384 |
| Name | DiplomacyMessageQueueShowNext |
| Range | 0x42b384-0x42b445 193 sha256:8873df19522bcde1c76ad505c20f7d17a711d7df83c05503a060a0f55d864f24 |
| System | 12 |
| File | 12_computer_players/0x42b384_DiplomacyMessageQueueShowNext.md |
| Status | written |
| Build order | 9 |
| Tracker | 959 |
| Rules | F33.15 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x478eb0:u32 a message is being shown (1) or not (0); 0x478ea8:ptr read position, the oldest entry waiting; 0x478eac:ptr write position, the next free entry; 0x4bf91c and 0x4bfdb4 (the addresses are used as numbers: the first entry and the end of the ring); the entry at the read position: + 0x0 (u32 sender), + 0x4 (u32 recipients mask), + 0x8 (i32 kind), + 0xc (u32 value_1, for kind -2 the text copy), + 0x10, + 0x14 (u32 value_2, value_3) |
| Writes | 0x478eb0:u32 a message is being shown (set to 1 while the entry is handled, then 0); 0x478ea8:ptr read position (moved on by one entry, back to 0x4bf91c after the last) |
| Random | none |
| Calls | 0x430a58 PointerPictureIsHeld; 0x454219 MovieWindowIsOpen; 0x42aefc DiplomacyTextMessageShow; 0x41f260 MemoryAllocationTableFree; 0x42aff0 DiplomaticNoticeTextBuildAndShow; 0x42ad8b VideoDiplomacyClipShow |
| Called by | 0x4362ca AllPlayersOrdersGive |
| Data | none |
| Tests |  |

## What it does

Shows the oldest waiting message of the diplomacy message ring, unless one is already being shown (0x478eb0), a picture is on the pointer (0x430a58), a video plays (0x454219) or nothing is waiting. Kind -2 opens the custom message box with the text copy (0x42aefc) and frees the copy (0x41f260), skipping both when the copy is 0; kind -1 shows a diplomatic notice (DiplomaticNoticeTextBuildAndShow 0x42aff0 with sender, mask and the three values); any other kind plays a diplomacy clip (0x42ad8b with sender, mask, kind and the clip); then the read position moves on by one entry.

## How it is used

AllPlayersOrdersGive 0x4362ca calls it on the host once for every player slot below the player count, after a computer colony's turn routine when the slot has one (0x4363ac, reached for the other slots too, 0x43635c) and on every machine once per pass of the wait for the humans' orders (0x4363d8). Draw order: it draws nothing itself; a kind -1 entry draws one number of the first generator inside DiplomaticNoticeTextBuildAndShow 0x42aff0 (mod 3, .343381); then both a kind -1 entry whose notice is shown and a kind -2 entry draw in DiplomacyTextMessageShow 0x42aefc, only when the local player is a recipient: the clip pick 0x42a970 (0x42af42) and, as the box opens, the box's own pick (0x42acbe); a kind of 0 or more draws in VideoDiplomacyClipShow 0x42ad8b that box's pick when the box opens and then, on the host, in each computer recipient's reaction 0x415775, as those files say.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                 ; 0x42b384-0x42b387
if u32[0x478eb0] message_being_shown != 0, return            ; 0x42b388-0x42b38f
if PointerPictureIsHeld 0x430a58() != 0, return     # a picture is on the pointer ; 0x42b395-0x42b39c
if MovieWindowIsOpen 0x454219() != 0, return     # a video is playing ; 0x42b3a2-0x42b3a9
if u32[0x478ea8] read_position == u32[0x478eac] write_position, return     # nothing waiting ; 0x42b3af-0x42b3ba
u32[0x478eb0] = 1                                            ; 0x42b3c0
ptr entry = u32[0x478ea8]     # the oldest entry waiting     ; 0x42b3ca
if i32[entry + 0x8] kind == -2     # custom chat text        ; 0x42b3d0-0x42b3d4
{
    if u32[entry + 0xc] text_copy != 0                       ; 0x42b3d6-0x42b3da
    {
        DiplomacyTextMessageShow 0x42aefc(u32[entry] sender, u32[entry + 0x4] recipients mask, u32[entry + 0xc] text_copy)     # the custom message box ; 0x42b3dc-0x42b3e4
        MemoryAllocationTableFree 0x41f260(u32[entry + 0xc])     # free the copy ; 0x42b3e9-0x42b3f1
    }
}
else
{
    if i32[entry + 0x8] == -1     # diplomatic notice         ; 0x42b3f3-0x42b3f7
    {
        DiplomaticNoticeTextBuildAndShow 0x42aff0(u32[entry], u32[entry + 0x4], u32[entry + 0xc], u32[entry + 0x10], u32[entry + 0x14]) ; 0x42b3f9-0x42b40c
    }
    else
    {
        VideoDiplomacyClipShow 0x42ad8b(u32[entry], u32[entry + 0x4], u32[entry + 0x8], u32[entry + 0xc])     # diplomacy clip: sender, mask, situation, clip ; 0x42b40e-0x42b419
    }
}
u32[0x478ea8] = u32[0x478ea8] + 0x1c                          ; 0x42b41e
if u32[0x478ea8] >= 0x4bfdb4 (unsigned), u32[0x478ea8] = 0x4bf91c     # past the last of the 42 entries: back to entry 0 ; 0x42b425-0x42b431
u32[0x478eb0] = 0                                            ; 0x42b43b-0x42b43d
frame pop ebx; pop ebp; ret                                  ; 0x42b442-0x42b444
```
