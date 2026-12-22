# 0x446b25 NetworkCapsuleQueueAdd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446b25 |
| Name | NetworkCapsuleQueueAdd |
| Range | 0x446b25-0x446b9e 121 sha256:953fbb0ca1e6731fb542f5cd9a6ded6605b55221b462ce46c7f268643628abb1 |
| System | 2 |
| File | 02_turn_flow/0x446b25_NetworkCapsuleQueueAdd.md |
| Status | written |
| Build order | 2 |
| Tracker | 1566 |
| Rules | Appendix: All actions are commands + T8 |
| Arguments | stdcall ret 4; capsule:ptr@[ebp+8] (a received 0x52-byte capsule) |
| Returns | i32@eax 1 when the capsule was queued and fewer than 75 wait and no sent capsule waits (bit 0x4 of 0x47fa90 clear); 0 when the ring is full (capsule dropped) or after queueing when 75 or more wait or bit 0x4 is set |
| Reads | 0x48011c:u32 capsule ring write position; 0x480118:u32 capsule ring read position; 0x480124:i32 capsules waiting in the ring; 0x47fa90:u8 busy bits (bit 0x4: a sent capsule still waits in the network library, set by 0x445300, cleared by 0x446b9e); 0x5728c4:capsule ring start (the address is used as a number; ring 0x5728c4-0x5748cc of 100 slots of 0x52 bytes); 0x5748cc:end of the capsule ring (the address is used as a number); 0x5748d0:u32 held-back count; 0x4805a9:text DEBUG.TXT line 'Internal Capsule Queue Overflowed!' |
| Writes | the ring slot at the write position (0x52 bytes); 0x48011c:u32 capsule ring write position (next slot, back to 0x5728c4 at the end); 0x480124:i32 capsules waiting (+ 1); 0x5748d0:u32 held-back count (+ 1 when the result is 0 after queueing) |
| Random | none |
| Calls | 0x430287 DebugLogMessageWrite; 0x45f2dc |
| Called by | 0x447134 NetworkCapsuleIncomingDispatch |
| Data | none |
| Tests |  |

## What it does

Adds a received capsule to the incoming capsule ring 0x5728c4-0x5748cc: when the next write slot would reach the read position the ring is full (at most 99 wait), and it writes 'Internal Capsule Queue Overflowed!' to DEBUG.TXT and returns 0 without queueing. Otherwise it copies the 0x52 bytes into the write slot, moves the write position on (wrapping to the start), adds 1 to the waiting count, and returns 1, or 0 (counted in 0x5748d0) when 75 or more capsules wait or bit 0x4 of 0x47fa90 is set.

## How it is used

Reached only from the network library's capsule handler 0x447134; the ring is emptied one capsule at a time by 0x446b9e into the command receiver 0x44717a, and cleared by NetworkCapsuleQueueClear 0x446c3f.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x446b25-0x446b28
ptr next_write = u32[0x48011c] capsule ring write position + 0x52     # the slot after the one to be written ; 0x446b29-0x446b2f
if next_write >= 0x5748cc (unsigned)     # past the end of the ring 0x5728c4-0x5748cc (100 slots of 0x52 bytes) ; 0x446b32-0x446b38
    next_write = 0x5728c4     # back to the ring start           ; 0x446b3a
if next_write == u32[0x480118] capsule ring read position     # ring full: one slot always stays empty, so at most 99 capsules wait ; 0x446b3f-0x446b45
{
    DebugLogMessageWrite 0x430287(0x4805a9)     # DEBUG.TXT line 'Internal Capsule Queue Overflowed!'; the capsule is dropped ; 0x446b47-0x446b4c
    return 0                                                      ; 0x446b51-0x446b53
}
memcpy 0x45f2dc(u32[0x48011c] capsule ring write position, argument 1 capsule, 0x52)     # copies the 0x52-byte capsule into its slot ; 0x446b55-0x446b65
u32[0x48011c] capsule ring write position = next_write            ; 0x446b68
u32[0x480124] capsules waiting = u32[0x480124] + 1                ; 0x446b6e
if i32[0x480124] >= 75 (signed) or (u8[0x47fa90] busy bits & 4) != 0     # 75 or more capsules waiting, or a sent capsule still waits in the network library ; 0x446b74-0x446b84
    i32 result = 0                                                ; 0x446b86-0x446b88
else
    i32 result = 1                                                ; 0x446b8a
if result == 0                                                    ; 0x446b8f-0x446b91
    u32[0x5748d0] held-back count = u32[0x5748d0] + 1     # counted here only; nothing in the program reads it ; 0x446b93
return result                                                    ; 0x446b9b
frame pop ebx; pop ebp; ret 4     # returns result              ; 0x446b99-0x446b9b
```
