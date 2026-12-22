# 0x415727 ComputerPlayerReplyMessageTypeFirstGeneratorRoll
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x415727 |
| Name | ComputerPlayerReplyMessageTypeFirstGeneratorRoll |
| Range | 0x415727-0x415775 78 sha256:a38b5421b5358263e2a32412d245b15bfb61ac961340462931535bee7495e55a |
| System | 12 |
| File | 12_computer_players/0x415727_ComputerPlayerReplyMessageTypeFirstGeneratorRoll.md |
| Status | written |
| Build order | 1 |
| Tracker | 527 |
| Rules | F33.16 |
| Arguments | stdcall ret 0xc; player:i32@[ebp+8] (the answering computer player); sender:i32@[ebp+0xc] (the player who sent the message); reply_table:ptr@[ebp+0x10] (reply table of the message type received: 3 rows of 4 i32 weights, by diplomacy value -1, 0, 1) |
| Returns | i32@eax the answer's message type: 35 insult, 36 threaten, 37 brag, 38 complain |
| Reads | 0x4b526c:i32 diplomacy odds, 7 x 7 x 32-bit, [player x 7 + sender]; reply_table + 16 x (value + 1) + 4 x i (i32 weights, i 0 to 2; the fourth weight is not read) |
| Writes | none |
| Random | first generator x1 @0x41572f |
| Calls | 0x440696 FirstGeneratorNext |
| Called by | 0x415775 ComputerPlayerDiplomacyMessageReaction |
| Data | computer_players.json#tables.reply_tables |
| Tests | T3-0x415727-01 |

## What it does

Draws once (FirstGeneratorNext 0x440696) and takes the draw mod 100 (unsigned); in the reply-table row of the player's diplomacy value toward the sender, subtracts the first three weights in turn and returns 35 + the index at which the remainder first reaches 0 or below, else 38 (complain).

## How it is used

The reply step 0x415775 calls it once per answer, with the table of the type received (0x475a54 insult, 0x4759c4 threaten, 0x4759f4 brag, 0x475a24 complain; spec .379612).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                ; 0x415727-0x41572b
ptr reply_table = argument 3     # reply table of the message type received: 3 rows (diplomacy value -1, 0, 1) of 4 32-bit weights ; 0x41572c
u32 draw = FirstGeneratorNext 0x440696()                         ; 0x41572f
i32 roll = draw mod 100     # unsigned division, remainder kept: 0 to 99 (the quotient is not used) ; 0x415734-0x41573b
i32 player = argument 1                                          ; 0x41573d
ptr odds_row = 0x4b526c + (player * 8 - player) * 4     # diplomacy odds, 7 x 7 x 32-bit: row of player ; 0x415740-0x415747
i32 diplomacy_value = i32[odds_row + argument 2 * 4]     # player's value toward the sender (argument 2): -1, 0 or 1 ; 0x41574e-0x415751
i32 row = diplomacy_value + 1                                    ; 0x415754
i32 choice = 0                                                   ; 0x415755
while choice < 3 (signed)     # tested at the end of each pass; the first pass always runs ; 0x415767-0x41576a
    roll = roll - i32[reply_table + row * 16 + choice * 4]       ; 0x415757-0x41575f
    if roll <= 0 (signed), leave the loop     # choice is taken ; 0x415762-0x415764
    choice = choice + 1                                          ; 0x415766
end
return choice + 35     # message type: 35 insult, 36 threaten, 37 brag, 38 complain (when no weight reached 0) ; 0x41576c
frame pop esi; pop ebx; pop ebp; ret 0xc                         ; 0x41576f-0x415772
```
