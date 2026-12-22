# 0x445300 NetworkCapsuleSend
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x445300 |
| Name | NetworkCapsuleSend |
| Range | 0x445300-0x44533e 62 sha256:4fe6eafc566529eb9bb3ac7a96aae4218650e13152f02804298db3bbeae24d3c |
| System | 0 |
| File | 00_program/0x445300_NetworkCapsuleSend.md |
| Status | written |
| Build order | 0 |
| Tracker | 1483 |
| Rules | Appendix; Formulas 36 |
| Arguments | stdcall ret 8; label:ptr@[ebp+8] (a debug label text: 'Broadcast', 'BroadcastText', 'BroadcastBlock', 'SendSlaveInfo' or 'Resend'; never read); capsule:ptr@[ebp+0xc] (the 0x52-byte capsule to send) |
| Returns | none (eax is left as the last call or subtraction left it; no caller reads it) |
| Reads | 0x574904:ptr network library NetSendCapsule; 0x574900:ptr network library NetSync; 0x47fa90:u32 busy bits |
| Writes | 0x47fa90:u32 busy bits (the 4 bit set when NetSendCapsule returns 1); the cursor (busy cursor IDC_WAIT through SetCursor, when NetSendCapsule returns 1); what NetSendCapsule and NetSync change in the network library |
| Random | none |
| Calls | indirect@0x445306; 0x465947; 0x465a67; indirect@0x445334 |
| Called by | 0x4466d8 SendGameSetup; 0x446945 SendCommand; 0x4469f6 SendCommandWithText; 0x446ac6 SendNetworkSaveBlock; 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Hands a capsule to the network library (NetSendCapsule). When that returns 1 (the capsule waits in the library's send queue) it shows the Windows busy cursor and sets the 4 bit of the busy bits 0x47fa90, which NetworkCapsuleQueueApplyNext 0x446b9e clears, setting the arrow cursor again, once the send queue is empty; when it returns 0 it calls the library's NetSync; -1 or any other result does nothing more.

## How it is used

The one send of every capsule: the command senders 0x446945 (label 'Broadcast') and SendCommandWithText 0x4469f6 ('BroadcastText'), the game setup SendGameSetup 0x4466d8 ('SendSlaveInfo', to one slot), the save transfer SendNetworkSaveBlock 0x446ac6 ('BroadcastBlock') and the command receiver 0x44717a ('Resend'). It draws no random number and reaches none.

## Pseudocode

```
frame push ebp; mov ebp, esp     # argument 1 (a debug label such as 'Broadcast', 'BroadcastText', 'BroadcastBlock', 'SendSlaveInfo', 'Resend') is never read ; 0x445300-0x445301
i32 send_result = call through u32[0x574904] NetSendCapsule(argument 2 capsule)     # network library: hands the 0x52-byte capsule to the network library ; 0x445303-0x445306
if send_result == -1, return     # nothing more (eax is then 0)   ; 0x44530c-0x44530f
if send_result == 0     # the decrement leaves eax 0 when the result was 0 ; 0x445311-0x445312
{
    call through u32[0x574900] NetSync()     # network library; then on to the frame exit ; 0x445334
}
else
{
    if send_result == 1     # the capsule waits in the network library's send queue ; 0x445314-0x445315
    {
        ptr wait_cursor = LoadCursorA 0x465947(0, 0x7f02)     # the standard busy cursor (IDC_WAIT) ; 0x445319-0x445320
        SetCursor 0x465a67(wait_cursor)                          ; 0x445325-0x445326
        u32[0x47fa90] busy_bits = u32[0x47fa90] | 4     # a sent capsule still waits; cleared, with the arrow cursor set again, by 0x446b9e when the send queue is empty ; 0x44532b
        go to the frame exit                                     ; 0x445332
    }
    go to the frame exit     # any other result: nothing more     ; 0x445317
}
frame pop ebp; ret 8     # eax is left as the last call or subtraction left it; no caller reads it ; 0x44533a-0x44533b
```
