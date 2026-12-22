# 0x446c3f NetworkCapsuleQueueClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446c3f |
| Name | NetworkCapsuleQueueClear |
| Range | 0x446c3f-0x446c4f 16 sha256:c5e392c135ff2189221e9943c7f617c4c762cccf6d573eb0818f07dcbe88493f |
| System | 2 |
| File | 02_turn_flow/0x446c3f_NetworkCapsuleQueueClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1568 |
| Rules | Appendix: All actions are commands |
| Arguments | cdecl; none |
| Returns | none (eax is left holding 0x5728c4) |
| Reads | 0x5728c4:capsule ring start (the address is used as a number; ring 0x5728c4-0x5748cc of 0x52-byte capsules) |
| Writes | 0x48011c:u32 capsule ring write position; 0x480118:u32 capsule ring read position (both set to 0x5728c4) |
| Random | none |
| Calls | none |
| Called by | 0x440fac GameCloseAndResourcesFree |
| Data | none |
| Tests |  |

## What it does

Empties the ring of received network capsules by setting both its read position (0x480118) and its write position (0x48011c) back to the ring start 0x5728c4; the capsule count at 0x480124 is left as it is.

## How it is used

Called by the program shutdown 0x440fac (at 0x441063) when its argument is not 0, just before NetShutdown.

## Pseudocode

```
ptr ring_start = 0x5728c4     # first 0x52-byte slot of the capsule ring 0x5728c4-0x5748cc ; 0x446c3f
u32[0x48011c] write_position = ring_start                        ; 0x446c44
u32[0x480118] read_position = ring_start     # the count at 0x480124 is left as it is ; 0x446c49
frame ret                                                        ; 0x446c4e
```
