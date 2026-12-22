# 0x44252a NetworkSynchronizationSingleWait
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44252a |
| Name | NetworkSynchronizationSingleWait |
| Range | 0x44252a-0x44253e 20 sha256:b22b3f81f3a01444e872fbf1eec1e9101d321dda9caa2dc2916ea5263bd7e1c0 |
| System | 13 |
| File | 13_interface/0x44252a_NetworkSynchronizationSingleWait.md |
| Status | written |
| Build order | 23 |
| Tracker | 1411 |
| Rules | UI U6.5 + T4; T8 |
| Arguments | cdecl; none |
| Returns | none (eax is what 0x4423ae left) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | 0x44235d NetworkSynchronizationStartTimeRecord; 0x4423ce NetworkSynchronizationWaitLoop; 0x4423ae ResynchingMachinesDialogClose |
| Called by | 0x45ba81 RaceDialogInitialize; 0x45bcef RaceDialogRun |
| Data | none |
| Tests |  |

## What it does

One network synchronization point with the Re-synching Machines box (UI .102667): it stamps the synchronization start time (0x44235d), runs one network synchronization wait (0x4423ce; nothing outside a network game) and closes the Re-synching Machines box if the wait opened it (0x4423ae). Unlike the turn synchronization NetworkSynchronizationWait 0x4424e5, it waits once and clears no turn-done bytes.

## How it is used

The Select Your Race synchronization (spec T4): RaceDialogRun 0x45bcef calls it at 0x45bcf3 before the dialog opens, and RaceDialogInitialize 0x45ba81 calls it again at 0x45ba95 in the dialog's WM_INITDIALOG, so every machine waits twice before the race picks. Draw order: its only draws are 0x4423ce's: in a network game the host draws one RandomShort 0x44066c at 0x44243a (second generator) after the wait, and each other machine draws one through command 50's receiver 0x446667 ('NetSyncDone', second generator) while it waits; nothing outside a network game; 0x44235d and 0x4423ae draw nothing. The main window's timer step GameTimerStep 0x444445, passed on by the wait's message pump, can add the first-generator draws of its movie and music ticks, as its file says; its copy check 0x42fe65 draws only from turn 20, and the turn counter is 0 at this point (0x441695).

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x44252a-0x44252b
NetworkSynchronizationStartTimeRecord 0x44235d()     # the synchronization start time u32[0x5720e8] = timeGetTime; the Re-synching Machines box opens 750 milliseconds after it ; 0x44252d
NetworkSynchronizationWaitLoop 0x4423ce()     # one network synchronization point; returns at once outside a network game ; 0x442532
ResynchingMachinesDialogClose 0x4423ae()     # close the Re-synching Machines box if it opened during the wait ; 0x442537
frame pop ebp; ret     # eax is what the last call left          ; 0x44253c-0x44253d
```
