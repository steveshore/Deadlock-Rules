# 0x410a20 ReceiveNetworkSaveTransferEnd
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410a20 |
| Name | ReceiveNetworkSaveTransferEnd |
| Range | 0x410a20-0x410a4a 42 sha256:188276581376daf1bc19b291594d7b9e1bcb4076660f79b4798b63550a3f8227 |
| System | 2 |
| File | 02_turn_flow/0x410a20_ReceiveNetworkSaveTransferEnd.md |
| Status | written |
| Build order | 22 |
| Tracker | 431;146 |
| Rules | T8 |
| Arguments | stdcall ret 4; command:ptr@[ebp+8] (the command record; not read) |
| Returns | none (eax is left from DeleteFileA) |
| Reads | 0x47fa90:u32 busy bits; 0x470078:text NetGame.Sav (the address is passed only) |
| Writes | 0x47fa90:u32 busy bits, bit 0x4000 (transfer in progress) cleared |
| Random | none |
| Calls | 0x410963 NetworkSaveTransferClose; 0x410565 NetworkLoadSavedGameAndClaimColony; 0x46588d |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Handles command 57, the end of the NetGame.Sav transfer: closes the received file and the transfer box, runs the network load 0x410565 on NetGame.Sav, deletes the file and clears busy bit 0x4000.

## How it is used

The routine draws no random number itself; the draws made through 0x410565 are as that routine's note gives them.

## Pseudocode

```
frame push ebp; mov ebp, esp     # the argument, the command record, is not read ; 0x410a20-0x410a21
NetworkSaveTransferClose 0x410963()     # closes the received NetGame.Sav file and the transfer box ; 0x410a23
NetworkLoadSavedGameAndClaimColony 0x410565(0x470078 "NetGame.Sav")     # network load of the received file ; 0x410a28-0x410a2d
DeleteFileA 0x46588d(0x470078 "NetGame.Sav")     # import; stdcall, removes its argument ; 0x410a32-0x410a37
u32[0x47fa90] = u32[0x47fa90] & 0xffffbfff     # busy bits: clear 0x4000, transfer in progress (set by the receiver 0x410886) ; 0x410a3c
frame pop ebp; ret 4                                               ; 0x410a46-0x410a47
```
