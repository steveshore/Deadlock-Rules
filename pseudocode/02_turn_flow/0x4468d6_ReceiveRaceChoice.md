# 0x4468d6 ReceiveRaceChoice
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4468d6 |
| Name | ReceiveRaceChoice |
| Range | 0x4468d6-0x4468ef 25 sha256:548f7c08764b292a6e3569635ee6973af16b6b206b54f3547b6ed7d22078fdfe |
| System | 2 |
| File | 02_turn_flow/0x4468d6_ReceiveRaceChoice.md |
| Status | written |
| Build order | 10 |
| Tracker | 1558;136 |
| Rules | T4 |
| Arguments | stdcall ret 4; capsule:ptr@[ebp+8] (the received command 47 capsule: 16-bit value +0x10 player, 16-bit value +0x12 race) |
| Returns | none |
| Reads | capsule+0x10:u16 player number; capsule+0x12:u16 race |
| Writes | none |
| Random | none |
| Calls | 0x45bc7c RaceChoiceApply |
| Called by | 0x44717a ReceivedCommandApply |
| Data | none |
| Tests |  |

## What it does

Receiver of network command 47: applies another player's race pick with RaceChoiceApply 0x45bc7c(player, race), taking both from the capsule's 16-bit values +0x10 and +0x12.

## How it is used

Reached from the command dispatcher 0x44717a; the sender is 0x44685c. Draw order: only the draw RaceChoiceApply 0x45bc7c makes through RaceDialogPickerAdvance 0x45b8cb (FreeRaceRandomPick 0x45b76c) for a human player when the round is not over.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4468d6-0x4468d7
ptr capsule = argument 1     # the received network capsule of command 47 ; 0x4468d9
u32 player = zx16(u16[capsule + 0x10])                           ; 0x4468dc
u32 race = zx16(u16[capsule + 0x12])                             ; 0x4468e0
RaceChoiceApply 0x45bc7c(player, race)                           ; 0x4468e4-0x4468e6
frame pop ebp; ret 4                                             ; 0x4468eb-0x4468ec
```
