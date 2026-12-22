# 0x436aaf EventMessageHandlerBattleReport
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436aaf |
| Name | EventMessageHandlerBattleReport |
| Range | 0x436aaf-0x436b07 88 sha256:0a36b3bd4557f6e95a733589085d28df95180addaf3987ad714404909834cf06 |
| System | 13 |
| File | 13_interface/0x436aaf_EventMessageHandlerBattleReport.md |
| Status | written |
| Build order | 21 |
| Tracker | 1163 |
| Rules | UI U7.2 |
| Arguments | stdcall ret 8; log_entry:i32@[ebp+8] (message log index of the battle report entry, message 30); events_window:u32@[ebp+0xc] (the Events box, never read) |
| Returns | none (eax is left from the last call) |
| Reads | 0x4d1ecc:u32 Events dialog handle (the box that called the handler); 0x5720d8:i32 message log count; 0x4dd8bc:u32 program handle |
| Writes | 0x47a860:u32 first-entry clip flag (set to 0, which it already holds) |
| Random | none |
| Calls | 0x4542a7 AdvisorClipWindowClose; 0x4659a7; 0x4357dc CombatReportCommand; 0x46598f; 0x465ab5 |
| Called by | ptr@0x47aabe |
| Data | events.json#tables.event_messages; dialogs.json |
| Tests |  |

## What it does

Handler of event message 30, the battle report (UI U7.2): closes the advisor clip window (0x4542a7) and ends the Events box with result 0 (EndDialog on 0x4d1ecc when set), runs the Combat Report (0x4357dc), then opens Current Events (dialog 10150, procedure 0x4366e5) again over the active window at the next log entry, n + 1; the test before the reopening (n below the log count) always passes, so the reopened box ends itself unseen when no later entry is shown.

## How it is used

Its pointer is message 30's handler in the event message table (0x47aabe, record 30 + 2 of the 18-byte records from 0x47a8a0); the Events box 0x4366e5 calls it at 0x436810 with the entry index and its window when the player presses OK on the battle report. The reopened box runs inside this call; when it ends, the outer procedure steps the shown index 0x4d2ad8 (now at or past the log count) and ends itself (0x436840). Draw order, covering the callees: it draws nothing itself; 0x4542a7 and EndDialog draw nothing; first the Combat Report's draws (0x4357dc: on a replay path BattleReplayStart's battle cries and the relayouts, as its How it is used gives; on the no-battle path none), then the reopened Events box's draws inside DialogBoxParamA (0x4366e5: per shown entry the draws of 0x4364c0 at 0x436521, 0x43652a and 0x42a9e8, on OK each handler's draws, Advice one draw, as its How it is used gives).

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx                       ; 0x436aaf-0x436ab2
i32 log_entry = argument 1     # message log index of the battle report entry (message 30); argument 2, the Events window, is not read ; 0x436ab3
AdvisorClipWindowClose 0x4542a7()                                ; 0x436ab6
if u32[0x4d1ecc] != 0     # 0x4d1ecc Events dialog handle ; 0x436abb-0x436ac2
    EndDialog 0x4659a7(u32[0x4d1ecc], 0)     # ends the Events box that called this handler, result 0 ; 0x436ac4-0x436acc
end
CombatReportCommand 0x4357dc()     # the Combat Report: picker, then the replay ; 0x436ad1
if log_entry < i32[0x5720d8] (signed)     # 0x5720d8 message log count; the entry's own index, so the test always passes ; 0x436ad6-0x436adc
    u32[0x47a860] = 0     # first-entry clip flag; it is 0 already (its data value and every other store) ; 0x436ade-0x436ae0
    log_entry = log_entry + 1                                    ; 0x436ae5
    u32 parent = GetActiveWindow 0x46598f()     # called after the last two arguments below are pushed ; 0x436aec
    DialogBoxParamA 0x465ab5(u32[0x4dd8bc], 0x27a6, parent, 0x4366e5, log_entry)     # 0x4dd8bc program handle; Current Events, dialog 10150, procedure 0x4366e5 EventMessageDialogProcedure, start entry n + 1; the result is not used ; 0x436ae6-0x436ae7, 0x436af1-0x436afd
end
frame pop ebx; pop ebp; ret 8                                    ; 0x436b02-0x436b04
```
