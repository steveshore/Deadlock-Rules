# 0x446667 ReceiveSynchronizationRandomNumberCheck
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446667 |
| Name | ReceiveSynchronizationRandomNumberCheck |
| Range | 0x446667-0x4466d8 113 sha256:885ae2069c4a1c4dd618ddc26a1b0449f2915832fc098ae9bdb1d316381d2997 |
| System | 2 |
| File | 02_turn_flow/0x446667_ReceiveSynchronizationRandomNumberCheck.md |
| Status | written |
| Build order | 2 |
| Tracker | 1553;139 |
| Rules | T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 50 message) |
| Returns | none |
| Reads | 0x4dd920:u32 local player; 0x47fab8:u32 host player; message + 0x14 (u16 lower 16 bits of the host's draw), + 0x16 (u16 upper 16 bits of the host's draw); 0x4804f4 text 'Random Numbers out of sync in NetSyncDone: received %lX, myRand %lX' (the address is used as a number) |
| Writes | 0x4dd934:u32 network synchronization answers counted (set to 1, on a computer other than the host); local text of 256 bytes (ebp - 0x100) |
| Random | second generator x1 @0x4466a6 |
| Calls | 0x44066c RandomShort; 0x461e8c; 0x430287 DebugLogMessageWrite |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 50 receiver: on a computer other than the host, sets 0x4dd934 to 1, draws once from the second generator (RandomShort 'NetSyncDone') and compares the draw with the host's draw in the message (16-bit value + 0x14 low, 16-bit value + 0x16 high); when they differ it only writes 'Random Numbers out of sync in NetSyncDone: received %lX, myRand %lX' to DEBUG.TXT. On the host it does nothing and draws nothing.

## How it is used

Run by the network command dispatcher 0x44717a for command 50. The sender is the host's network synchronization point WaitSync 0x4423ce, which draws RandomShort 'WaitSync' (0x44243a) and sends its low and upper 16 bits with the turn number (0x442440-0x44245f); this receiver's one draw keeps each other computer's second generator in step with that host draw.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, 0xffffff00; push ebx      ; 0x446667-0x446670
ptr message = argument 1     # the received command 50 message   ; 0x446671
if u32[0x4dd920] local_player != u32[0x47fab8] host_player     # the host does nothing ; 0x446674-0x446680
    u32[0x4dd934] sync_answers = 1     # marks the synchronization as done on this computer ; 0x446682
    u32 received = (zx16(u16[message + 0x14]) & 0xffff) | (zx16(u16[message + 0x16]) << 16)     # the host's draw: lower 16 bits, upper 16 bits ; 0x44668c-0x44669f
    u32 own = RandomShort 0x44066c(0x4804e8)     # second generator draw, labeled 'NetSyncDone' ; 0x4466a1-0x4466a6
    if received != own     # random numbers out of step ; 0x4466ab-0x4466ad
        call 0x461e8c(address of local_0x100, 0x4804f4, received, own)     # C runtime sprintf into the 256-byte local text: 'Random Numbers out of sync in NetSyncDone: received %lX, myRand %lX' ; 0x4466af-0x4466c2
        DebugLogMessageWrite 0x430287(address of local_0x100)     # writes the text to DEBUG.TXT ; 0x4466c5-0x4466cc
    end
end
frame pop ebx; mov esp, ebp; pop ebp; ret 4                      ; 0x4466d1-0x4466d5
```
