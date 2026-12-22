# 0x445511 ReceiveColonyLeavesGame
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445511 |
| Name | ReceiveColonyLeavesGame |
| Range | 0x445511-0x44552e 29 sha256:4e09e904ee2667914c4e1af27df200fb7392cc35da02e476980097d98c70bdaf |
| System | 2 |
| File | 02_turn_flow/0x445511_ReceiveColonyLeavesGame.md |
| Status | written |
| Build order | 22 |
| Tracker | 1492;106 |
| Rules | T7 |
| Arguments | stdcall ret 4; command_record:ptr@[ebp+8] (the received command 13 record; + 0x10 u16 player number of the leaving colony) |
| Returns | none |
| Reads | 0x47fab0:u32 connection kind (-1 no network); command_record + 0x10 (u16 player number) |
| Writes | none (0x441d98 writes) |
| Random | none |
| Calls | 0x441d98 ColonyLeavesGameApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receiver of command 13: in a network game (connection kind 0x47fab0 not -1) removes the colony whose player number is the record's 16-bit value + 0x10 (0x441d98); with no network it does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x445511-0x445512
if u32[0x47fab0] != -1     # connection kind: only in a network game ; 0x445514-0x44551b
{
    ptr command_record = argument 1     # the received command 13 record ; 0x44551d
    u32 player = zx16(u16[command_record + 0x10])     # the leaving colony's player number ; 0x445520
    ColonyLeavesGameApply 0x441d98(player)                       ; 0x445524-0x445525
}
frame pop ebp; ret 4                                             ; 0x44552a-0x44552b
```
