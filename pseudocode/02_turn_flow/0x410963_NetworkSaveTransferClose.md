# 0x410963 NetworkSaveTransferClose
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410963 |
| Name | NetworkSaveTransferClose |
| Range | 0x410963-0x41099f 60 sha256:8ee0825f392b37ad366e46bd932b73eb8ed80cf1b8afbad1a3be293cc3ffa485 |
| System | 2 |
| File | 02_turn_flow/0x410963_NetworkSaveTransferClose.md |
| Status | written |
| Build order | 0 |
| Tracker | 429 |
| Rules | UI U6.5 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x470084:ptr NetGame.Sav file of the save transfer (C runtime file, 0 none); 0x4d2d10:u32 progress box window (the Downloading Save Game box, dialog 18500) |
| Writes | 0x470084:ptr NetGame.Sav file of the save transfer (set to 0); 0x4d2d10:u32 progress box window (set to 0) |
| Random | none |
| Calls | 0x46130c; 0x4659c5 |
| Called by | 0x410a20 ReceiveNetworkSaveTransferEnd; 0x440fac GameCloseAndResourcesFree |
| Data | none |
| Tests |  |

## What it does

Closes the save transfer: closes the NetGame.Sav file 0x470084 when one is open (C runtime fclose) and destroys the progress box 0x4d2d10 when one is open, setting each cell to 0.

## How it is used

Called when the transfer ends (command 57, 0x410a20, before the game loads) and at every game close (0x440fac).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x410963-0x410964
if u32[0x470084] != 0     # NetGame.Sav file of the transfer is open ; 0x410966-0x41096d
    call 0x46130c(u32[0x470084])     # C runtime fclose; pop ecx removes the argument ; 0x41096f-0x41097a
    u32[0x470084] = 0                                            ; 0x41097b-0x41097d
end
if u32[0x4d2d10] != 0     # progress box window is open          ; 0x410982-0x410989
    DestroyWindow 0x4659c5(u32[0x4d2d10])                        ; 0x41098b-0x410991
    u32[0x4d2d10] = 0                                            ; 0x410996-0x410998
end
frame pop ebp; ret                                               ; 0x41099d-0x41099e
```
