# 0x44533e ReceiveEndTurnOfAllPlayers
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44533e |
| Name | ReceiveEndTurnOfAllPlayers |
| Range | 0x44533e-0x44535b 29 sha256:a6d3281fd2cdcb799aa36ec0f6037755b883c07eb98f03a6ba2393e3bb378412 |
| System | 2 |
| File | 02_turn_flow/0x44533e_ReceiveEndTurnOfAllPlayers.md |
| Status | written |
| Build order | 0 |
| Tracker | 1484;142 |
| Rules | T2 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 53 message, not read) |
| Returns | none |
| Reads | none |
| Writes | 0x4ed514:u8 player record + 8 turn done (player records, 7 of 0x25e bytes from 0x4ed50c), set to 1 for slots 0 to 6 |
| Random | none |
| Calls | none |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 53 receiver: sets the turn-done byte (player record + 8) to 1 for all seven player slots, whatever their player type.

## How it is used

Run by the network command dispatcher 0x44717a for command 53. Its only sender, 0x44535b (game master only), is called by nothing, so this never runs in play.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44533e-0x44533f
# the message argument is not read
i32 slot = 0                                                     ; 0x445341
while slot < 7 (signed)     # tested at the end of each pass; the first pass always runs ; 0x445352-0x445355
    u8[0x4ed514 + slot * 0x25e] = 1     # player record + 8 turn done, set for every slot 0 to 6 whatever its type ; 0x445343-0x445349
    slot = slot + 1                                              ; 0x445351
end
frame pop ebp; ret 4                                             ; 0x445357-0x445358
```
