# 0x443536 ShipmentLogMessagesPost
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x443536 |
| Name | ShipmentLogMessagesPost |
| Range | 0x443536-0x4435c5 143 sha256:bda597520d6a4551ace59b0ded991114570ca6220be4c858f5626d84f86b128d |
| System | 4 |
| File | 04_economy/0x443536_ShipmentLogMessagesPost.md |
| Status | written |
| Build order | 8 |
| Tracker | 1435;193 |
| Rules | F22.1; F23.2 |
| Arguments | cdecl, no arguments read |
| Returns | none |
| Reads | 0x47ff74:i32 shipment log count (0 to 100); 0x5720ec:shipment log (20-byte entries: + 0 i32 supplier territory number, + 4 i32 receiver territory number, + 8 i32 resource 1 to 10, + 0xc i32 units, + 0x10 i32 fee; the address is used as a number); 0x4a111c:u32 resource name pointers (11, by resource); 0x4f241e:territory records (0x6ce bytes each; the address is used as a number); territory + 0x1a (i16 territory number), + 0x20 (i8 owner) |
| Writes | none (0x437118 writes the message log) |
| Random | none |
| Calls | 0x461e8c; 0x437118 EventMessagePostWithLogValues |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | strings.json |
| Tests |  |

## What it does

Posts one message 48 for each entry of the shipment log (spec F22.1, F23.2), in log order, to the owner of the receiving territory: the text "<units> <resource name>" made by sprintf (0x461e8c, format "%d %s"), the supplying and receiving territory records and the fee; the two extra fields are the receiver's territory number and fee x 256 + resource (wraps). It does not clear the log; 0x443516 does (0x44352f), called by the economy step 0x4404a9.

## How it is used

Called once a turn by the main routine 0x442dd1 at 0x443207, after the step label "6", among the start-of-turn steps (F23.2), so the shipments of the last resolve are reported.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x400; push ebx, esi, edi     # text buffer of 1,024 bytes at local_0x400 ; 0x443536-0x443541
i32 index = 0                                                    ; 0x443542
go to test                                                       ; 0x443544
loop: ptr entry = 0x5720ec + index * 20     # shipment log entry  ; 0x443546-0x44354e
ptr receiver = 0x4f241e + i32[entry + 4] * 0x6ce     # receiving territory record (entry + 4 its number) ; 0x443554-0x44355b
call 0x461e8c(address of local_0x400, "%d %s" 0x47ffcc, i32[entry + 0xc], u32[0x4a111c + i32[entry + 8] * 4])     # sprintf: units, then the resource name ; 0x443561-0x44357f
EventMessagePostWithLogValues 0x437118(sx8(i8[receiver + 0x20]), 48, address of local_0x400, 0x4f241e + i32[entry + 0] * 0x6ce, receiver, i32[entry + 0x10], sx16(i16[receiver + 0x1a]), (i32[entry + 0x10] << 8) | i32[entry + 8])     # post message 48 to the receiver's owner: text, supplier record, receiver record, fee; log fields +8 = receiver number, +0xc = fee x 256 + resource (wraps) ; 0x443582-0x4435b0
index = index + 1                                                ; 0x4435b5
test: if index < i32[0x47ff74] (signed), go to loop     # shipment log count ; 0x4435b6-0x4435bc
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret             ; 0x4435be-0x4435c4
```
