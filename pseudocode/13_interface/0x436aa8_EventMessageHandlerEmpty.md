# 0x436aa8 EventMessageHandlerEmpty
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x436aa8 |
| Name | EventMessageHandlerEmpty |
| Range | 0x436aa8-0x436aaf 7 sha256:a3f42c7c1cf34805a06c2d564bca0ffc9f0d3eeacd55f65ab1c8024692ea64b5 |
| System | 13 |
| File | 13_interface/0x436aa8_EventMessageHandlerEmpty.md |
| Status | written |
| Build order | 0 |
| Tracker | 1162 |
| Rules | UI U7.2 |
| Arguments | stdcall ret 8; entry:i32@[ebp+8] (message log index, not read); dialog:u32@[ebp+0xc] (Current Events window, not read) |
| Returns | none (eax is left as it was) |
| Reads | none |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | ptr@0x47a8b4; ptr@0x47a8c6; ptr@0x47a8d8; ptr@0x47a8ea; ptr@0x47a8fc; ptr@0x47a90e; ptr@0x47a920; ptr@0x47a932; ptr@0x47a944; ptr@0x47a956; ptr@0x47a968; ptr@0x47a97a; ptr@0x47a98c; ptr@0x47a99e; ptr@0x47a9b0; ptr@0x47a9c2; ptr@0x47a9d4; ptr@0x47a9e6; ptr@0x47a9f8; ptr@0x47aa0a; ptr@0x47aa1c; ptr@0x47aa2e; ptr@0x47aa40; ptr@0x47aa52; ptr@0x47aa64; ptr@0x47aa76; ptr@0x47aa88; ptr@0x47aa9a; ptr@0x47aaac; ptr@0x47aad0; ptr@0x47aae2; ptr@0x47aaf4; ptr@0x47ab06; ptr@0x47ab18; ptr@0x47ab2a; ptr@0x47ab3c; ptr@0x47ab4e; ptr@0x47ab60; ptr@0x47ab72; ptr@0x47ab84; ptr@0x47ab96; ptr@0x47aba8; ptr@0x47abba; ptr@0x47abcc; ptr@0x47ac02; ptr@0x47ac14; ptr@0x47ac26; ptr@0x47ac38; ptr@0x47ac4a; ptr@0x47ac5c; ptr@0x47ac6e; ptr@0x47ac80; ptr@0x47ac92; ptr@0x47aca4; ptr@0x47acb6; ptr@0x47acc8; ptr@0x47acec; ptr@0x47acfe; ptr@0x47ad10; ptr@0x47ad22; ptr@0x47ad46; ptr@0x47ad58; ptr@0x47ad6a; ptr@0x47ad7c; ptr@0x47ad8e; ptr@0x47ada0; ptr@0x47adb2; ptr@0x47adc4; ptr@0x47add6; ptr@0x47ade8; ptr@0x47adfa; ptr@0x47ae0c; ptr@0x47ae1e; ptr@0x47ae30; ptr@0x47ae42; ptr@0x47ae54; ptr@0x47ae66; ptr@0x47ae78; ptr@0x47ae8a; ptr@0x47ae9c; ptr@0x47aeae; ptr@0x47aec0; ptr@0x47aed2; ptr@0x47aee4; ptr@0x47aef6; ptr@0x47af08; ptr@0x47af50; ptr@0x47af62; ptr@0x47af74; ptr in 0x4366e5 |
| Data | events.json#tables.event_messages |
| Tests |  |

## What it does

The empty event message handler: takes two arguments and does nothing.

## How it is used

It is the handler (+2) of most records of the event message table; Current Events (0x4366e5) compares a record's handler with it and skips the call when OK is pressed.

## Pseudocode

```
# does nothing with its two arguments
frame push ebp; mov ebp, esp                                 ; 0x436aa8-0x436aa9
frame pop ebp; ret 8                                         ; 0x436aab-0x436aac
```
