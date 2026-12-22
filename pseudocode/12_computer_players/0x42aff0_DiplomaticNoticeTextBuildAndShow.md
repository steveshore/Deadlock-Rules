# 0x42aff0 DiplomaticNoticeTextBuildAndShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42aff0 |
| Name | DiplomaticNoticeTextBuildAndShow |
| Range | 0x42aff0-0x42b204 532 sha256:717b2e7aa637246612189f9d249a42af85389e6491407feae7f788758668acd4 |
| System | 12 |
| File | 12_computer_players/0x42aff0_DiplomaticNoticeTextBuildAndShow.md |
| Status | written |
| Build order | 4 |
| Tracker | 956 |
| Rules | F33.15 |
| Arguments | stdcall ret 0x14; sender:i32@[ebp+8] (sender's player number); recipients:u32@[ebp+0xc] (recipients mask, bit n for player n; passed on to 0x42aefc); kind:u32@[ebp+0x10] (notice kind 0 to 8; checked unsigned); value_a:i32@[ebp+0x14] (player number for kinds 0, 2, 3; resource code for kind 4; territory number for kinds 5 to 7; building type for kind 8); value_b:i32@[ebp+0x18] (price per unit for kind 4; territory number for kind 8; else not read) |
| Returns | none |
| Reads | 0x4ed50e:i8 player records + 2 race (0x25e-byte records from 0x4ed50c), of the sender and of player value_a; 0x470da4:i16 diplomacy notice string numbers (value per entry: race x 27 + kind x 3 + pick; 6001 to 6027 for race 0); 0x4dd8bc:u32 program handle; 0x478ea4:i32 player named by the last kind-3 notice (starts at -1); 0x4a1068:ptr race name strings (one 32-bit pointer per race); 0x4a10c4:ptr resource name strings by resource code; 0x4979a4:ptr building table + 0 name text (40-byte records); 0x4f241e:territory records, 0x6ce bytes each (the record address is passed as the territory's name text) |
| Writes | 0x478ea4:i32 player named by the last kind-3 notice (set to value_a for a kind-3 notice that is not dropped); the 512-byte local texts (format at ebp-0x200, notice at ebp-0x400) |
| Random | first generator x1 @0x42b010 |
| Calls | 0x440696 FirstGeneratorNext; 0x465917; 0x461e8c; 0x42aefc DiplomacyTextMessageShow |
| Called by | 0x42b384 DiplomacyMessageQueueShowNext |
| Data | strings.json#tables.diplomacy_texts; races.csv; buildings.csv |
| Tests |  |

## What it does

Builds and shows a computer diplomatic notice (spec F33.15 .343381): it draws a number from the first generator, picks one of the three strings for the sender's race and the notice kind (16-bit value table 0x470da4, string number by LoadStringA), and for kinds 0 to 8 fills it with the kind's names (races, resource and price, territory, building type) through sprintf 0x461e8c, then passes the text to 0x42aefc, which opens the custom message box when the local player is a recipient and, on the host, gives it to each computer recipient's reply routine. A kind above 8 shows nothing, and a kind-3 notice naming the same player as the last kind-3 notice (0x478ea4) is dropped.

## How it is used

Called by the computer message queue's show step 0x42b384 for each queued kind -1 entry (arguments: entry + 0 sender, + 4 mask, + 0xc kind, + 0x10, + 0x14). Draw order: its own first-generator draw at 0x42b010 comes first, on every call, also when the notice is then dropped; then the draws of 0x42aefc (its clip pick 0x42a970 calls the first generator) when the local player is a recipient.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xfffffc00; push ebx; push esi; push edi ; 0x42aff0-0x42affb
# format_text: 512 bytes at [ebp - 0x200]; notice_text: 512 bytes at [ebp - 0x400]
u32 kind = argument 3     # notice kind 0 to 8 ; 0x42affc
i32 sender = argument 1     # sender's player number ; 0x42afff
i32 sender_race = sx8(i8[0x4ed50e + sender * 0x25e])     # 0x4ed50e player records + 2 race (signed multiply by 0x12f, then x 2) ; 0x42b002-0x42b008
u32 random_number = FirstGeneratorNext 0x440696()                ; 0x42b010
u32 pick = random_number mod 3     # unsigned remainder, 0 to 2 ; 0x42b015-0x42b01e
i32 string_number = sx16(i16[0x470da4 + sender_race * 54 + kind * 6 + pick * 2])     # 0x470da4 notice string numbers, 3 16-bit values per kind, 9 kinds per race (6001 to 6027 for race 0); read before the kind is checked ; 0x42b02c-0x42b03f
LoadStringA 0x465917(u32[0x4dd8bc], string_number, address of format_text, 0x1ff)     # 0x4dd8bc program handle ; 0x42b020-0x42b02b, 0x42b043-0x42b04a
if kind > 8 (unsigned)     # no such notice: nothing is shown ; 0x42b04f-0x42b052
    return     # jumps to the frame ; 0x42b052
end
switch kind     # jump table 0x42b05f ; 0x42b058
# table 0x42b05f, 36 bytes (jump)
case 0:     # war declaration: the sender's race and player argument 4's race ; 0x42b083
    call 0x461e8c(address of notice_text, address of format_text, u32[0x4a1068 + sender_race * 4], u32[0x4a1068 + sx8(i8[0x4ed50e + argument 4 * 0x25e]) * 4])     # sprintf; 0x4a1068 race name strings; cdecl, the caller removes 16 bytes ; 0x42b083-0x42b0c1
    break     # on to the message box ; 0x42b0c4
case 1:     # peace request: the sender's race ; 0x42b0c9
    call 0x461e8c(address of notice_text, address of format_text, u32[0x4a1068 + sx8(i8[0x4ed50e + sender * 0x25e]) * 4])     # sprintf; cdecl, the caller removes 12 bytes ; 0x42b0c9-0x42b0f1
    break                                                        ; 0x42b0f4
case 2:     # we were attacked, help us: player argument 4's race ; 0x42b0f9
    call 0x461e8c(address of notice_text, address of format_text, u32[0x4a1068 + sx8(i8[0x4ed50e + argument 4 * 0x25e]) * 4])     # sprintf ; 0x42b0f9-0x42b122
    break                                                        ; 0x42b125
case 3:     # player argument 4 is about to win, join us: player argument 4's race ; 0x42b12a
    if argument 4 == u32[0x478ea4]     # 0x478ea4 player named by the last kind-3 notice shown (starts at -1): the same player again is dropped ; 0x42b12a-0x42b133
        return     # jumps to the frame ; 0x42b133
    end
    u32[0x478ea4] = argument 4                                   ; 0x42b139-0x42b13c
    call 0x461e8c(address of notice_text, address of format_text, u32[0x4a1068 + sx8(i8[0x4ed50e + argument 4 * 0x25e]) * 4])     # sprintf ; 0x42b141-0x42b16a
    break                                                        ; 0x42b16d
case 4:     # offer to buy resource argument 4 at price argument 5 per unit ; 0x42b16f
    call 0x461e8c(address of notice_text, address of format_text, u32[0x4a10c4 + argument 4 * 4], argument 5)     # sprintf; 0x4a10c4 resource name strings by resource code; cdecl, the caller removes 16 bytes ; 0x42b16f-0x42b18f
    break                                                        ; 0x42b192
case 5, 6, 7:     # refusal to give up, wanting back, or invasion of territory argument 4 ; 0x42b194
    call 0x461e8c(address of notice_text, address of format_text, 0x4f241e + argument 4 * 0x6ce)     # sprintf; 0x4f241e territory records, 0x6ce bytes each (signed multiply, lower 32 bits kept): the record starts with its name text ; 0x42b194-0x42b1b5
    break                                                        ; 0x42b1b8
case 8:     # complaint about a new building of type argument 4 in territory argument 5 ; 0x42b1ba
    call 0x461e8c(address of notice_text, address of format_text, u32[0x4979a4 + argument 4 * 40], 0x4f241e + argument 5 * 0x6ce)     # sprintf; 0x4979a4 building table, 40-byte records, + 0 name text ; 0x42b1ba-0x42b1e8
end
DiplomacyTextMessageShow 0x42aefc(sender, argument 2, address of notice_text)     # opens the custom message box when the local player is in the recipients mask argument 2, and on the host calls the diplomacy reply routine (personality table + 0x10, 0x470b20) of each computer recipient ; 0x42b1eb-0x42b1f6
frame pop edi; pop esi; pop ebx; mov esp, ebp; pop ebp; ret 0x14 ; 0x42b1fb-0x42b201
```
