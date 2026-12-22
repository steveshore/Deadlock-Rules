# 0x445d69 ReceiveMoveColonistsBetweenTerritories
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445d69 |
| Name | ReceiveMoveColonistsBetweenTerritories |
| Range | 0x445d69-0x445dd5 108 sha256:b9da369a6d87c581a07e49c348f3dc78abb32dc55a755bdbeb05d78b53f37d94 |
| System | 3 |
| File | 03_territories/0x445d69_ReceiveMoveColonistsBetweenTerritories.md |
| Status | written |
| Build order | 8 |
| Tracker | 1521;122 |
| Rules | W5 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (command 30 record) |
| Returns | none (eax is left as the last call left it) |
| Reads | 0x4f241e:territory records (0x6ce bytes each, territory n at 0x4f241e + n x 0x6ce; the address is used as a number); 0x480470: text 'Error in Net Move Population!' (passed to 0x44540c); command + 0x12 (u16: bits 0 to 13 number of colonists, bit 14 full re-staffing switch), + 0x14 (u16 source territory number), + 0x16 (u16 destination territory number) |
| Writes | none (0x43f65c writes; the log line goes to the debug log) |
| Random | none |
| Calls | 0x43f65c ColonistMoveCheckAndApply; 0x44540c CommandFailureDebugLineWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receives command 30 (spec W5): it makes the colonist move 0x43f65c from the source to the destination territory with the count (bits 0 to 13 of the value at + 0x12) and the re-staffing switch (bit 14). When the move is refused it only writes 'Error in Net Move Population!' and the command's fields to the debug log (0x44540c).

## How it is used

Run by the command dispatcher 0x44717a for command 30 sent by 0x445dd5. It does not compare the command's player with the territories' owner; 0x43f65c checks only that both territories have the same owner.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -8; push ebx; push esi; push edi ; 0x445d69-0x445d71
ptr command = argument 1     # command 30 record                ; 0x445d72
i32 count = zx16(u16[command + 0x12]) & 0x3fff     # local_0x4: the number of colonists, bits 0 to 13 ; 0x445d75-0x445d7e
i32 full_reassignment = 1                                        ; 0x445d81
if (u8[command + 0x13] & 0x40) == 0, full_reassignment = 0     # bit 0x4000 of the value at + 0x12 ; 0x445d86-0x445d8c
# full_reassignment is stored at 0x445d8d (local_0x8)
ptr source = 0x4f241e + zx16(u16[command + 0x14]) * 0x6ce     # territory record of the source number; product signed, lower 32 bits kept ; 0x445d8d-0x445d9a
ptr destination = 0x4f241e + zx16(u16[command + 0x16]) * 0x6ce     # territory record of the destination number ; 0x445da0-0x445daa
if call 0x43f65c(source, destination, count, full_reassignment) == 0     # the colonist move; 0 when refused ; 0x445db0-0x445dbf
    call 0x44540c(0x480470 "Error in Net Move Population!", command)     # writes the text and the command's fields to the debug log ; 0x445dc1-0x445dc7
end
frame pop edi; pop esi; pop ebx; pop ecx; pop ecx; pop ebp; ret 4 ; 0x445dcc-0x445dd2
```
