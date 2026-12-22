# 0x44540c CommandFailureDebugLineWrite
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44540c |
| Name | CommandFailureDebugLineWrite |
| Range | 0x44540c-0x445487 123 sha256:d32cfa762e8c71b30fd2b42865865114b686b8932380bc8c022f2fe8a9e0b61c |
| System | 2 |
| File | 02_turn_flow/0x44540c_CommandFailureDebugLineWrite.md |
| Status | written |
| Build order | 2 |
| Tracker | 1489 |
| Rules | Appendix: All actions are commands |
| Arguments | stdcall ret 8; text:ptr@[ebp+8] (zero-ended message text); command:ptr@[ebp+0xc] (the command record, or 0) |
| Returns | none (eax is left as 0x430287 left it) |
| Reads | 0x4801e0:text format '%s\nPlayer: %d Item: %d Data1: %d Data2: %d'; command + 0x10 (u16 player), + 0x12 (u16 item), + 0x14 (u16 data 1), + 0x16 (u16 data 2); the text |
| Writes | a 500-byte line buffer on the stack; DEBUG.TXT through 0x430287 |
| Random | none |
| Calls | 0x461e8c; 0x430287 DebugLogMessageWrite |
| Called by | 0x44562e ReceiveUnitMove; 0x44572c ReceiveUnitDisband; 0x4458c0 ReceiveMoveOneWorkerBetweenBuildings; 0x445af8 ReceiveQueueUnit; 0x445bb1 ReceiveRemoveUnitFromQueue; 0x445c3f ReceiveBuildingBarShares; 0x445cf5 ReceiveBuildingSettings; 0x445d69 ReceiveMoveColonistsBetweenTerritories; 0x445f02 ReceiveMoveResourcesByHand; 0x445fd6 ReceiveResourceSale; 0x446356 ReceiveUnitOrderField |
| Data | none |
| Tests |  |

## What it does

Writes one DEBUG.TXT line for a command a receiver could not apply: with a command record, the text followed on a new line by the command's player, item and two data 16-bit values (sprintf 0x461e8c, format 0x4801e0); without one, the text alone (copied inline). The line goes out through 0x430287.

## How it is used

The command receivers call it with their failure text and the command when the unit or building is not found or the command does not fit (spec .175729); the line is the only effect, the command does nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -500 (room for the 500-byte line buffer); push ebx, esi, edi ; 0x44540c-0x445417
ptr command = argument 2     # the command record, or 0          ; 0x445418
ptr text = argument 1     # the message text (zero-ended)          ; 0x44541b
if command != 0                                                   ; 0x44541e-0x445420
{
    # sprintf(buffer, "%s\nPlayer: %d Item: %d Data1: %d Data2: %d", text, the four 16-bit values of the command)
    i32 count = sprintf 0x461e8c(address of u8 buffer[500] at local_0x1f4, 0x4801e0, text, zx16(u16[command + 0x10]) player, zx16(u16[command + 0x12]) item, zx16(u16[command + 0x14]) data 1, zx16(u16[command + 0x16]) data 2)     # then jumps past the copy ; 0x445422-0x44544b
}
else
{
    # copy the text with its ending zero byte into the buffer (inline string copy)
    u32 length = length of text + 1     # repne scasb on a zero byte, counter starting at -1, then not ; 0x44544d-0x44545c
    ptr source = text; ptr destination = address of buffer     # edi back to the start of the text, then exchanged with esi ; 0x44545e-0x445464
    copy length / 4 (unsigned, rounds down) 32-bit words from source to destination ; 0x445466-0x445469
    copy length & 3 single bytes after them                       ; 0x44546b-0x445470
}
DebugLogMessageWrite 0x430287(address of buffer)     # writes the buffer as one DEBUG.TXT line ; 0x445472-0x445479
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 8              ; 0x44547e-0x445484
```
