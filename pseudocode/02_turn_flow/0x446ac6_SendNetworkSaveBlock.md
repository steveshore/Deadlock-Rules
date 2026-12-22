# 0x446ac6 SendNetworkSaveBlock
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x446ac6 |
| Name | SendNetworkSaveBlock |
| Range | 0x446ac6-0x446b24 94 sha256:1d595b68ecfa83c284270a805a12c5e0e7215ea777d627d632e071fe0171004d |
| System | 2 |
| File | 02_turn_flow/0x446ac6_SendNetworkSaveBlock.md |
| Status | written |
| Build order | 4 |
| Tracker | 1564 |
| Rules | Appendix: All actions are commands + T8 |
| Arguments | stdcall ret 4; block:ptr@[ebp+8] (64 bytes of the packed saved game, from the buffer 0x4b469c) |
| Returns | none (eax is left as 0x446aaa left it, or holding 0 outside a network game) |
| Reads | 0x4dd928:u32 network game flag; 0x47fab4:u8 session of this game; 0x4dd920:u16 local player; 0x48059a:text 'BroadcastBlock' (passed to 0x445300); the 64 bytes of the block |
| Writes | a 0x54-byte capsule on the stack: + 0 (u8 session), + 1 (u8 0xff), + 2 (u8 0xfe), + 3 (u8 command type 56), + 8 (u32 size 0x52), + 0x10 (u16 local player), + 0x12 (64 data bytes); the capsule is sent through 0x445300 |
| Random | none |
| Calls | 0x45f2dc; 0x445300 NetworkCapsuleSend; 0x446aaa NetworkSendQueueWaitUntilEmpty |
| Called by | 0x410651 NetworkLoadSavedGamePickSendAndLoad |
| Data | none |
| Tests |  |

## What it does

In a network game only (0x4dd928), sends one 64-byte block of the saved game to every machine as command 56: it builds a 0x52-byte capsule (session 0x47fab4, bytes 0xff 0xfe, type 56, size 0x52, the local player, then the 64 bytes), sends it with 0x445300 and waits with NetworkSendQueueWaitUntilEmpty 0x446aaa until the library has sent it.

## How it is used

The sender of the network save transfer 0x410651 calls it once for each 64-byte packet of each packed 0x400-byte chunk (at 0x41078a); ReceiveNetworkSaveBlock 0x410938 applies it on the other machines.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x54 (room for one 0x54-byte capsule at local_0x54) ; 0x446ac6-0x446ac9
if u32[0x4dd928] network game flag != 0     # nothing is sent outside a network game ; 0x446acc-0x446ad3
{
    # build the capsule: u8 capsule[0x54] at local_0x54 (bytes + 4 to + 7 and + 0xc to + 0xf are left as the stack holds them)
    u8 capsule[1] = 0xff                                          ; 0x446ad5
    u8 capsule[2] = 0xfe                                          ; 0x446ad9
    u8 capsule[0] = u8[0x47fab4] session of this game             ; 0x446add-0x446ae2
    u32 capsule[8] = 0x52     # capsule size in bytes             ; 0x446ae5
    u8 capsule[3] = 0x38     # command 56: network save, receive a block ; 0x446aec
    u16 capsule[0x10] = u16[0x4dd920] local player     # the sending player ; 0x446af0-0x446af6
    memcpy 0x45f2dc(address of capsule[0x12], argument 1 block, 0x40)     # the 64 bytes of the block ; 0x446afa-0x446b08
    NetworkCapsuleSend 0x445300(0x48059a, address of capsule)     # sends the capsule to every machine; 0x48059a is the text 'BroadcastBlock' ; 0x446b0b-0x446b14
    NetworkSendQueueWaitUntilEmpty 0x446aaa()     # waits until the network library has sent it ; 0x446b19
}
frame mov esp, ebp; pop ebp; ret 4                                ; 0x446b1e-0x446b21
```
