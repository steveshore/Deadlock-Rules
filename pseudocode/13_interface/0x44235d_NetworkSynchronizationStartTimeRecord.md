# 0x44235d NetworkSynchronizationStartTimeRecord
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44235d |
| Name | NetworkSynchronizationStartTimeRecord |
| Range | 0x44235d-0x44236c 15 sha256:14b14475368bd6af55d1b49ed81fa2aea0d928223c46c3b67e73d94fd6dfb5ad |
| System | 13 |
| File | 13_interface/0x44235d_NetworkSynchronizationStartTimeRecord.md |
| Status | written |
| Build order | 0 |
| Tracker | 1406 |
| Rules | UI U6.5 |
| Arguments | cdecl; none |
| Returns | none (no caller reads eax) |
| Reads | none |
| Writes | 0x5720e8:u32 start time of the network synchronization, in milliseconds |
| Random | none |
| Calls | 0x465b81 |
| Called by | 0x410565 NetworkLoadSavedGameAndClaimColony; 0x4424e5 NetworkSynchronizationWait; 0x44252a NetworkSynchronizationSingleWait |
| Data | none |
| Tests |  |

## What it does

Records the start time of a network synchronization, from which 0x44236c counts the 750 milliseconds before the Re-synching Machines box opens.

## Pseudocode

```
frame push ebp; mov ebp, esp ; 0x44235d-0x44235e
u32[0x5720e8] synchronization_start_time = timeGetTime 0x465b81()     # milliseconds since Windows started ; 0x442360-0x442365
frame pop ebp; ret ; 0x44236a-0x44236b
```
