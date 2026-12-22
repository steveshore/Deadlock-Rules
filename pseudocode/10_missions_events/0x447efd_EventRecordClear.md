# 0x447efd EventRecordClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x447efd |
| Name | EventRecordClear |
| Range | 0x447efd-0x447f13 22 sha256:16db02c7fb789f38ec94adb649681d25d67bda23724be979646b50ad4af441f3 |
| System | 10 |
| File | 10_missions_events/0x447efd_EventRecordClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1592 |
| Rules | F15.1 |
| Arguments | stdcall ret 4; record:ptr@[ebp+8] (event record, one of the 50 at 0x5749a0) |
| Returns | none (eax keeps what memset returns, the record pointer; no caller uses it) |
| Reads | none |
| Writes | record+0x0-0x1c:u8 the whole event record set to 0 (type 0 frees the slot) |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x447f13 EventHandlerNoEvent; 0x447f22 EventHandlerPlague; 0x44800e EventHandlerHappyColonists; 0x4480bf EventHandlerNewBonus; 0x44813d EventHandlerNoBonus; 0x4481bb EventHandlerNativeJoin; 0x448271 EventHandlerEarthquake; 0x4483ab EventHandlerNoSatellite; 0x448417 EventHandlerCropPlague |
| Data | none |
| Tests | T3-0x447efd-01 |

## What it does

Sets all 0x1c bytes of an event record to 0, which frees its slot.

## How it is used

Called by the event handlers when an event ends or does not apply, and by the type 0 handler 0x447f13.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x447efd-0x447efe
call 0x45f34c(record, 0, 0x1c)     # memset: the whole 0x1c-byte event record to 0 (type 0 frees the slot); cdecl; record = argument 1 ; 0x447f00-0x447f0c
frame pop ebp; ret 4     # eax keeps what memset returned        ; 0x447f0f-0x447f10
```
