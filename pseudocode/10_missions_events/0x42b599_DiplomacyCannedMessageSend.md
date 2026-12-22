# 0x42b599 DiplomacyCannedMessageSend
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42b599 |
| Name | DiplomacyCannedMessageSend |
| Range | 0x42b599-0x42b5d8 63 sha256:b3c79c4ddcd50381a4c261d615b8ad9541e0c56e511a4456f5cbf7f600ddc30c |
| System | 10 |
| File | 10_missions_events/0x42b599_DiplomacyCannedMessageSend.md |
| Status | written |
| Build order | 23 |
| Tracker | 963 |
| Rules | Assets: Videos + F37.1 |
| Arguments | stdcall ret 4; situation:i32@[ebp+8] (35 insult, 36 threat, 37 brag, 38 complaint; any other value does nothing) |
| Returns | none (eax is left as the last step left it) |
| Reads | 0x4dd920:u32 local player; 0x47fa78:ptr local player record (+ 0x38 i8 recipients last chosen in the Send Message dialog, a bit per player) |
| Writes | none (0x42b204 writes the message queue) |
| Random | none |
| Calls | 0x42aa11 VideoDiplomacyClipPickLeastPlayed; 0x42b204 DiplomacyMessageQueueAdd |
| Called by | 0x444b09 MainWindowCommand |
| Data | none |
| Tests |  |

## What it does

Menu commands 413 to 416 (Send Insult, Threat, Brag, Complaint): for situation 35 to 38 (signed test) picks the least-played clip of that situation for the local player's race (0x42aa11) and puts the message in the message queue 0x42b204 from the local player to the recipients last chosen in the Send Message dialog (local player record + 0x38), with situation, clip and three zeros.

## How it is used

Called by the menu and toolbar command switch 0x444b09 with 35, 36, 37 and 38. Draw order: it draws nothing itself; 0x42aa11 draws once (the random starting clip).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                                ; 0x42b599-0x42b59c
i32 situation = argument 1     # 35 insult, 36 threat, 37 brag, 38 complaint ; 0x42b59d
if situation >= 35 and situation <= 38 (signed)     # any other number: nothing ; 0x42b5a0-0x42b5a8
{
    i32 clip_number = VideoDiplomacyClipPickLeastPlayed 0x42aa11(u32[0x4dd920], situation)     # least-played clip of the situation for the local player's race ; 0x42b5aa-0x42b5b7
    DiplomacyMessageQueueAdd 0x42b204(u32[0x4dd920], sx8(i8[u32[0x47fa78] + 0x38]), situation, clip_number, 0, 0, 0)     # message queue: from the local player, to the recipients last chosen in the Send Message dialog (local player record + 0x38, a bit per player), situation, clip ; 0x42b5bc-0x42b5ce
}
frame pop ebx; pop ebp; ret 4                                         ; 0x42b5d3-0x42b5d5
```
