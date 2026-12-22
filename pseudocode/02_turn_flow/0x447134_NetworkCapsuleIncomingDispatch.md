# 0x447134 NetworkCapsuleIncomingDispatch
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447134 |
| Name | NetworkCapsuleIncomingDispatch |
| Range | 0x447134-0x44717a 70 sha256:48aa01945379354cd59774a79c4398becd08b09523461a757866cbf0d3bff0aa |
| System | 2 |
| File | 02_turn_flow/0x447134_NetworkCapsuleIncomingDispatch.md |
| Status | written |
| Build order | 3 |
| Tracker | 1578 |
| Rules | Appendix: All actions are commands + T8 |
| Arguments | stdcall ret 4; capsule:ptr@[ebp+8] (a capsule handed over by the network library) |
| Returns | i32@eax 1 for command types 2, 7 and 8; for every other type the result of NetworkCapsuleQueueAdd 0x446b25 |
| Reads | capsule + 3 (u8 command type); 0x574938:ptr network library ComInvited; 0x57493c:ptr network library ComAccepted |
| Writes | the incoming capsule ring through 0x446b25 |
| Random | none |
| Calls | indirect@0x447155; indirect@0x447163; 0x446b25 NetworkCapsuleQueueAdd |
| Called by | ptr in 0x44195c |
| Data | none |
| Tests |  |

## What it does

The routine the network library calls for each capsule that arrives: command type 2 is ignored and 1 returned; type 7 goes to the library's ComInvited and type 8 to its ComAccepted, each returning 1; every other type is queued by NetworkCapsuleQueueAdd 0x446b25, whose result it returns.

## How it is used

Given to the network library as its dispatcher by GameVariablesReset 0x44195c (NetInitDispatcherFunc 0x574914, at 0x441acf); nothing in the exe calls it directly.

## Pseudocode

```
frame push ebp; mov ebp, esp                                      ; 0x447134-0x447135
ptr capsule = argument 1     # the capsule the network library hands over ; 0x447137
u8 command_type = u8[capsule + 3]                                 ; 0x44713a
if command_type == 2                                              ; 0x44713d-0x447140
    return 1     # not queued                                     ; 0x44714d-0x447152
if command_type == 7                                              ; 0x447142-0x447145
{
    call through u32[0x574938] ComInvited(capsule)     # network library; it removes its own argument (no stack fix-up follows) ; 0x447154-0x447155
    return 1                                                      ; 0x44715b-0x447160
}
if command_type == 8                                              ; 0x447147-0x447149
{
    call through u32[0x57493c] ComAccepted(capsule)     # network library; it removes its own argument ; 0x447162-0x447163
    return 1                                                      ; 0x447169-0x44716e
}
return NetworkCapsuleQueueAdd 0x446b25(capsule)     # every other type goes into the incoming capsule ring ; 0x44714b, 0x447170-0x447171
frame pop ebp; ret 4                                              ; 0x447176-0x447177
```
