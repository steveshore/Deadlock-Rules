# 0x410886 ReceiveNetworkSaveTransferStart
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410886 |
| Name | ReceiveNetworkSaveTransferStart |
| Range | 0x410886-0x410938 178 sha256:b61d59ac2e259136ede6528a11f16f2ee81d1990ab1d749b09c905c665488e77 |
| System | 13 |
| File | 13_interface/0x410886_ReceiveNetworkSaveTransferStart.md |
| Status | written |
| Build order | 0 |
| Tracker | 427;144 |
| Rules | UI U6.5; T8 |
| Arguments | stdcall ret 4; message:ptr@[ebp+8] (the received network message of command 55) |
| Returns | none |
| Reads | message + 0x14 (u16 high half of the saved game's size), + 0x16 (u16 low half); 0x470084:ptr NetGame.Sav file of the save transfer (C runtime file, 0 none); 0x4d2d10:u32 progress box window; 0x4dd8bc:u32 program handle; 0x4dd8c4:u32 main window |
| Writes | 0x47fa90:u32 busy bits (bit 0x4000, save transfer in progress, set); 0x470084:ptr NetGame.Sav file of the save transfer (closed and set to 0, then the new file or 0 when it could not be created); 0x4b424c:u32 bytes of the saved game received so far (set to 0); 0x4b4248:u32 size of the saved game being transferred; 0x4b4244:u32 message counter of the sender's bar update (set to 0); 0x4b4288:u32 fill offset of the packed-chunk buffer (set to 0); 0x4d2d10:u32 progress box window (the Downloading Save Game box, dialog 18500) |
| Random | none |
| Calls | 0x46130c; 0x4659c5; 0x46162c; 0x465abb |
| Called by | 0x44717a ReceivedCommandApply |
| Data | dialogs.json |
| Tests |  |

## What it does

Network save transfer, command 55 (the receiving side): marks a transfer in progress (busy bit 0x4000), closes the NetGame.Sav file and the progress box of any earlier transfer, opens NetGame.Sav anew for writing ('wb+'), sets the received count, the message counter and the packed-chunk fill offset to 0, takes the saved game's size from the message (16-bit value + 0x14 as the high half, 16-bit value + 0x16 as the low half) and opens the modeless Downloading Save Game box (dialog 18500, procedure 0x410074) owned by the main window.

## How it is used

Called by the network command dispatch 0x44717a for command 55 (0x44751b); the blocks then come with command 56 (0x410938), each chunk ends with command 58 (0x41099f) and command 57 (0x410a20) ends the transfer; 0x410963 closes the file and the box and clears bit 0x4000.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                           ; 0x410886-0x410889
ptr message = argument 1     # the received network message of command 55 ; 0x41088a
u32[0x47fa90] = u32[0x47fa90] | 0x4000     # busy bits: save transfer in progress ; 0x41088d
if u32[0x470084] != 0     # NetGame.Sav file of an earlier transfer still open ; 0x410897-0x41089e
    call 0x46130c(u32[0x470084])     # C runtime fclose; the caller removes the argument ; 0x4108a0-0x4108ab
    u32[0x470084] = 0                                            ; 0x4108ac-0x4108ae
end
if u32[0x4d2d10] != 0     # progress box window still open    ; 0x4108b3-0x4108ba
    DestroyWindow 0x4659c5(u32[0x4d2d10])     # the handle is not set to 0 here; it is overwritten below ; 0x4108bc-0x4108c2
end
u32[0x470084] = call 0x46162c(0x470078, 0x4700e2)     # C runtime fopen('NetGame.Sav', 'wb+'); 0 when it fails, not tested here ; 0x4108c7-0x4108d9
u32[0x4b424c] = 0     # bytes of the saved game received so far ; 0x4108de-0x4108e0
u32 size_high = zx16(u16[message + 0x14]) & 0xffff               ; 0x4108e5-0x4108e9
u32 size_low = zx16(u16[message + 0x16]) & 0xffff                ; 0x4108ee-0x4108f2
u32[0x4b4248] = size_low + (size_high << 16)     # size of the saved game being transferred ; 0x4108f8-0x4108fd
u32[0x4b4244] = 0     # message counter of the sender's bar update (every 16 messages); the receiver does not use it ; 0x410903-0x410905
u32[0x4b4288] = 0     # fill offset of the packed-chunk buffer ; 0x41090a-0x41090c
u32[0x4d2d10] = CreateDialogParamA 0x465abb(u32[0x4dd8bc], 0x4844, u32[0x4dd8c4], 0x410074, 0)     # program handle, dialog 18500 Downloading Save Game, owner the main window, procedure 0x410074; modeless ; 0x410911-0x41092e
frame pop ebx; pop ebp; ret 4                                    ; 0x410933-0x410935
```
