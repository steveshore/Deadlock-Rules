# 0x446d1d ReceiveNewGameMasterAnswer
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446d1d |
| Name | ReceiveNewGameMasterAnswer |
| Range | 0x446d1d-0x446d37 26 sha256:bd076944a19619c3be94f3612b5166b2c64b110d0f6b945eedb73946d8ec608f |
| System | 2 |
| File | 02_turn_flow/0x446d1d_ReceiveNewGameMasterAnswer.md |
| Status | written |
| Build order | 0 |
| Tracker | 1574;141 |
| Rules | T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 52 message, not read) |
| Returns | none |
| Reads | 0x47fab8:u32 host player; 0x4dd920:u32 local player; 0x4dd92c:u32 answers counted (the cell of the next free slot for a joining player) |
| Writes | 0x4dd92c:u32 answers counted (plus 1, on the host only) |
| Random | none |
| Calls | none |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 52 receiver: on the host (the new game master) only, adds 1 to the count of humans that have answered its announcement; on any other computer it does nothing.

## How it is used

Run by the network command dispatcher 0x44717a for command 52; the host change 0x446dd6 sets the count to 1 first and waits until it reaches the number of humans less 1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x446d1d-0x446d1e
# the message argument is not read
if u32[0x47fab8] host_player == u32[0x4dd920] local_player     # only the new host counts ; 0x446d20-0x446d2b
    u32[0x4dd92c] answers_counted = u32[0x4dd92c] + 1     # the same cell as the next free slot for a joining player ; 0x446d2d
end
frame pop ebp; ret 4                                             ; 0x446d33-0x446d34
```
