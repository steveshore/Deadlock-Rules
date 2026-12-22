# 0x446b9e NetworkCapsuleQueueApplyNext
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446b9e |
| Name | NetworkCapsuleQueueApplyNext |
| Range | 0x446b9e-0x446c3f 161 sha256:06e6405dd46eb7582347b5d5efa45ab988f895691bfb07cdecc5e49b9de9d34d |
| System | 2 |
| File | 02_turn_flow/0x446b9e_NetworkCapsuleQueueApplyNext.md |
| Status | written |
| Build order | 22 |
| Tracker | 1567 |
| Rules | Appendix: All actions are commands |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when one capsule was taken from the ring and applied, 0 when the ring is empty or a capsule is already being applied (0x480120 set) |
| Reads | 0x574964:ptr network library IsNetQueueEmpty; 0x574974:ptr network library NetInitAllReceives; 0x47fa90:u32 busy bits; 0x480124:i32 capsules waiting in the ring; 0x480120:u32 capsule being applied (guard against a nested call); 0x480118:u32 capsule ring read position; 0x48011c:u32 capsule ring write position; 0x5728c4:capsule ring start (the address is used as a number; 100 slots of 0x52 bytes); 0x5748cc:end of the capsule ring (the address is used as a number) |
| Writes | 0x47fa90:u32 busy bits (the 4 bit cleared when the send queue is empty); 0x480120:u32 capsule being applied (1 while 0x44717a runs, then 0); 0x480118:u32 capsule ring read position (next slot, back to 0x5728c4 at the end); 0x480124:i32 capsules waiting (- 1); the cursor (arrow, through SetCursor); what the command receiver 0x44717a changes |
| Random | none |
| Calls | indirect@0x446ba2; 0x465947; 0x465a67; indirect@0x446bce; indirect@0x446c1f; 0x44717a ReceivedCommandApply |
| Called by | 0x444445 GameTimerStep; 0x446945 SendCommand; 0x4469f6 SendCommandWithText; 0x446dd6 NetworkSessionDropPlayer; 0x45541a SaleOfferBuyerDialogProcedure |
| Data | none |
| Tests |  |

## What it does

When the network library's send queue is empty (IsNetQueueEmpty), clears the 4 bit of 0x47fa90, sets the arrow cursor and, if no received capsule waits, calls NetInitAllReceives. Then, unless a capsule is already being applied (0x480120) or the incoming ring is empty, it takes the oldest capsule, moves the read position on (wrapping to the ring start), takes 1 from the waiting count (calling NetInitAllReceives when that reaches 0), applies the capsule through the command receiver 0x44717a with 0x480120 set, and returns 1; otherwise it returns 0.

## How it is used

The only path from the incoming ring (filled by NetworkCapsuleQueueAdd 0x446b25) to the command receiver 0x44717a. The timer step 0x444445 and the timer of 0x45541a (0x455690) call it until it returns 0; the senders 0x446945 and SendCommandWithText 0x4469f6, and 0x446dd6, call it once per pass of their wait loops, so it can be reached again from inside a command being applied, where the 0x480120 guard makes it apply nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                             ; 0x446b9e-0x446ba1
if (i32 queue_empty = call through u32[0x574964] IsNetQueueEmpty()) != 0     # the network library has sent everything ; 0x446ba2-0x446baa
{
    u32[0x47fa90] busy bits = u32[0x47fa90] & 0xfffffffb     # clears the 4 bit (a sent capsule still waits; set by 0x445300) ; 0x446bac
    ptr arrow = LoadCursorA 0x465947(0, 0x7f00)     # the standard arrow cursor (IDC_ARROW) ; 0x446bb3-0x446bba
    SetCursor 0x465a67(arrow)     # every time the queue is empty, ending the wait cursor 0x445300 set ; 0x446bbf-0x446bc0
    if u32[0x480124] capsules waiting in the ring == 0            ; 0x446bc5-0x446bcc
        call through u32[0x574974] NetInitAllReceives()     # network library                  ; 0x446bce
}
if u32[0x480120] capsule being applied != 0     # a capsule is being applied already (this routine was reached again from inside 0x44717a) ; 0x446bd4-0x446bdb
    return 0                                                       ; 0x446c3a-0x446c3e
if u32[0x480118] capsule ring read position == u32[0x48011c] capsule ring write position     # the ring is empty ; 0x446bdd-0x446be8
    return 0                                                       ; 0x446c3a-0x446c3e
u32[0x480120] capsule being applied = 1                            ; 0x446bea
ptr capsule = u32[0x480118]     # the oldest waiting capsule (0x52 bytes) ; 0x446bf4
u32[0x480118] = u32[0x480118] + 0x52     # read position to the next slot ; 0x446bfa
if u32[0x480118] >= 0x5748cc (unsigned)     # past the end of the ring 0x5728c4-0x5748cc ; 0x446c01-0x446c0b
    u32[0x480118] = 0x5728c4     # back to the ring start           ; 0x446c0d
u32[0x480124] = u32[0x480124] - 1                                  ; 0x446c17
if u32[0x480124] == 0     # this was the last waiting capsule      ; 0x446c1d
    call through u32[0x574974] NetInitAllReceives()                ; 0x446c1f
ReceivedCommandApply 0x44717a(capsule)     # the command receiver applies it ; 0x446c25-0x446c26
u32[0x480120] capsule being applied = 0                            ; 0x446c2b-0x446c2d
return 1                                                           ; 0x446c32
frame pop ebx; pop ebp; ret                                        ; 0x446c37-0x446c39
```
