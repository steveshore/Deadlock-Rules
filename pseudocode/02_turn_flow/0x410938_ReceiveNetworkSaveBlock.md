# 0x410938 ReceiveNetworkSaveBlock
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410938 |
| Name | ReceiveNetworkSaveBlock |
| Range | 0x410938-0x410963 43 sha256:a9ecf1e5a51dd3bf84f1236b45e565d74160a0b197acb00563c5c92d18413329 |
| System | 2 |
| File | 02_turn_flow/0x410938_ReceiveNetworkSaveBlock.md |
| Status | written |
| Build order | 0 |
| Tracker | 428;145 |
| Rules | UI U6.5; T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received network message of command 56) |
| Returns | none |
| Reads | message + 0x12 (64 data bytes); 0x4b4288:u32 fill offset of the packed-chunk buffer |
| Writes | 0x4b469c packed-chunk buffer of the save transfer (64 bytes at the fill offset); 0x4b4288:u32 fill offset of the packed-chunk buffer (+ 64) |
| Random | none |
| Calls | 0x45f2dc |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Network save transfer, command 56: appends the message's 64 data bytes (from message + 0x12) to the packed-chunk buffer 0x4b469c at the fill offset 0x4b4288 and adds 64 to the offset.

## How it is used

Called by the network command dispatch 0x44717a (0x447523); the offset is set to 0 when a transfer starts (0x410886, 0x41090c) and after each chunk is unpacked and written (command 58, 0x41099f, 0x4109f8).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x410938-0x410939
ptr message = argument 1     # the received network message (command 56) ; 0x41093d
call 0x45f2dc(0x4b469c + u32[0x4b4288], message + 0x12, 0x40)     # C runtime memcpy: 64 data bytes appended to the packed-chunk buffer at its fill offset ; 0x41093b, 0x410940-0x410955
u32[0x4b4288] = u32[0x4b4288] + 0x40     # fill offset; no limit is tested ; 0x410958
frame pop ebp; ret 4                                             ; 0x41095f-0x410960
```
