# 0x4371aa MessageLogClear
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4371aa |
| Name | MessageLogClear |
| Range | 0x4371aa-0x4371e8 62 sha256:c743e1b33b3a8acb20b86bb9ef6874e59a97614e80dfe1b0c0647fe405e3105a |
| System | 13 |
| File | 13_interface/0x4371aa_MessageLogClear.md |
| Status | written |
| Build order | 0 |
| Tracker | 1172;186;205 |
| Rules | Appendix: Event messages; F23.2 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | none |
| Writes | 0x571db8-0x5720d8 message log entries (50 entries of 16 bytes: +0 message number, +4 text pointer, +8 and +0xc two values), all set to 0; 0x5720d8:u32 message log count (0); 0x47a85c:ptr next free byte of the message log text area (set to 0x4d1ed4); 0x4d1ed4-0x4d2ad4 message log text area (3,072 bytes), all set to 0 |
| Random | none |
| Calls | 0x45f34c |
| Called by | 0x4378f0 SaveFileMessageLogBlockRead; 0x438579 SavedGameFileRead; 0x442dd1 MainRoutineAndTurnLoop; 0x454473 MovieVictoryOrDefeatPlay |
| Data | save_layout.json#records.message_log; events.json#tables.event_messages |
| Tests |  |

## What it does

Empties the event message log: the 50 entries and the 3 KB text area are set to 0 (C runtime memset 0x45f34c), the count to 0, and the text area's next free byte back to its start.

## How it is used

Main routine calls 36 (0x44316f) and 55 (0x443311, every turn), the load (0x438634) and the log block reader (0x437905), and the victory or defeat movie 0x454473 (0x4544ce) before its transcript.

## Pseudocode

```
frame push ebp; mov ebp, esp                                     ; 0x4371aa-0x4371ab
call 0x45f34c(0x571db8, 0, 0x320)     # memset: the message log entries, 50 entries of 16 bytes, to 0; cdecl ; 0x4371ad-0x4371be
u32[0x5720d8] = 0     # message log count                        ; 0x4371c1-0x4371c3
u32[0x47a85c] = 0x4d1ed4     # next free byte of the text area: its start ; 0x4371c8
call 0x45f34c(0x4d1ed4, 0, 0xc00)     # memset: the message log text area, 3,072 bytes, to 0; cdecl ; 0x4371d2-0x4371e3
frame pop ebp; ret                                               ; 0x4371e6-0x4371e7
```
