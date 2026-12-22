# 0x44664d ReceiveSynchronizationAcknowledgment
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44664d |
| Name | ReceiveSynchronizationAcknowledgment |
| Range | 0x44664d-0x446667 26 sha256:0a084203677f1fb1131455aa780638e22091c34687589cf6055d5bdac070b42e |
| System | 2 |
| File | 02_turn_flow/0x44664d_ReceiveSynchronizationAcknowledgment.md |
| Status | written |
| Build order | 0 |
| Tracker | 1552;138 |
| Rules | T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received command 49 message, not read) |
| Returns | none |
| Reads | 0x4dd920:u32 local player; 0x47fab8:u32 host player; 0x4dd934:u32 network synchronization answers counted |
| Writes | 0x4dd934:u32 network synchronization answers counted (plus 1, on the host only) |
| Random | none |
| Calls | none |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Command 49 receiver: on the host only, adds 1 to the count of synchronization answers at 0x4dd934; on any other computer it does nothing.

## How it is used

Run by the network command dispatcher 0x44717a for command 49. On the other computers command 50 (0x446667) sets the same cell 0x4dd934 to 1.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44664d-0x44664e
# the message argument is not read
if u32[0x4dd920] local_player == u32[0x47fab8] host_player     # only the host counts ; 0x446650-0x44665b
    u32[0x4dd934] sync_answers = u32[0x4dd934] + 1               ; 0x44665d
end
frame pop ebp; ret 4                                             ; 0x446663-0x446664
```
