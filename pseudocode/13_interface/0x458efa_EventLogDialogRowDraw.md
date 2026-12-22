# 0x458efa EventLogDialogRowDraw
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x458efa |
| Name | EventLogDialogRowDraw |
| Range | 0x458efa-0x458f4a 80 sha256:2b4868619e58fab6d15890cf060548c288f53eb914910d9cc94ba8561df1d0e1 |
| System | 13 |
| File | 13_interface/0x458efa_EventLogDialogRowDraw.md |
| Status | written |
| Build order | 6 |
| Tracker | 1946 |
| Rules | UI U7.1 |
| Arguments | stdcall ret 0xc; dialog:ptr@[ebp+8] (not read); word_parameter:u32@[ebp+0xc] (not read); draw_item:ptr@[ebp+0x10] (Windows draw-item record: + 8 row number, + 0x10 state bits, + 0x2c item data = log entry number) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x571db8:u32 message log entries + 0 message number (16-byte entries); 0x571db8+0x4:ptr message log entries + 4 text; 0x47a8aa:i16 event message table + 0xa picture number (18-byte records); 0x483fcc:frame records of the small event pictures, 16 bytes each (the address is passed only) |
| Writes | none |
| Random | none |
| Calls | 0x436440 EventMessageIndexFindByNumber; 0x43a978 PanelPictureListItemDrawOnDeviceContext |
| Called by | 0x458f68 EventLogDialogProcedure |
| Data | events.json#tables.event_messages; sprite_groups.json#groups |
| Tests |  |

## What it does

Draws one Event Log row (list 6): for the log entry in the row's item data it finds the message record by number and draws that record's small event picture in a 32 x 32 box with the entry's text beside it, the text broken between words. A list with no row (row number -1) draws nothing.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi                 ; 0x458efa-0x458efe
ptr draw_item = argument 3     # Windows draw-item record: + 8 row number, + 0x10 state bits, + 0x2c the row's item data ; 0x458eff
if i32[draw_item + 0x8] != -1     # -1 = the list has no row     ; 0x458f02-0x458f06
    ptr log_entry = 0x571db8 + u32[draw_item + 0x2c] * 16     # message log entry: + 0 message number, + 4 text ; 0x458f08-0x458f10
    i32 message_index = EventMessageIndexFindByNumber 0x436440(u32[log_entry])     # 0 to 97 in the event message table ; 0x458f16-0x458f18
    ptr picture = 0x483fcc + (sx16(i16[0x47a8aa + message_index * 18]) << 4)     # event message record + 0xa: picture number; 16-byte frame records of the small event pictures ; 0x458f1d-0x458f2b
    PanelPictureListItemDrawOnDeviceContext 0x43a978(draw_item, u32[draw_item + 0x10], picture, u32[log_entry + 0x4], 32, 32, 0x10)     # state, frame record, text, width, height; text format 0x10 = break lines between words ; 0x458f31-0x458f3f
end
frame pop esi; pop ebx; pop ebp; ret 0xc                         ; 0x458f44-0x458f47
```
