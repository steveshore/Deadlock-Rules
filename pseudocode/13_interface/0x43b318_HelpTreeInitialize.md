# 0x43b318 HelpTreeInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x43b318 |
| Name | HelpTreeInitialize |
| Range | 0x43b318-0x43b39b 131 sha256:5ffca99c2b54f5fcee8492dea192598530d59b6a7ebbd8b1ac6f7a0705e57006 |
| System | 13 |
| File | 13_interface/0x43b318_HelpTreeInitialize.md |
| Status | written |
| Build order | 0 |
| Tracker | 1269;168 |
| Rules | F37.3 |
| Arguments | cdecl; none |
| Returns | none |
| Reads | 0x47f124 help tree root entry "On-Line Help System" (28-byte entry): +0xe ptr children (the 12 topics, 0x47efd4), +0x16 i16 number of children; topic entries + 0xe ptr children, + 0x16 i16 number of children; 0x47fa80:u32 small-sprites flag; 0x47f028 Technology topic entry (topic 3): +0xe ptr children, +0x16 i16 number of children (34) |
| Writes | topic entry + 0x18:u16 place among the root's children (0 to 11); child entry of each topic + 0x18:u16 place among the topic's children; Technology topic child entry + 0x8:ptr picture (set to 0 when the small-sprites flag is set) |
| Random | none |
| Calls | none |
| Called by | 0x442dd1 MainRoutineAndTurnLoop |
| Data | strings.json#tables.help_tree |
| Tests |  |

## What it does

Numbers the help tree once at program start: each of the root's 12 topics gets its place among the topics (+0x18) and each topic's children their place among that topic's children, so the entries below the topics (Time Dilation's entry, which is no topic's child, keeps 0). When the small-sprites flag 0x47fa80 is set, it also clears the picture (+8) of every child of the Technology topic.

## How it is used

Main routine call 18 "InitHelp" (0x443081), before every start menu (after a game the program goes back to 0x443064, 0x443455).

## Pseudocode

```
frame push ebx; push esi                                         ; 0x43b318-0x43b319
ptr root = 0x47f124     # help tree root entry "On-Line Help System" (entries of 28 bytes) ; 0x43b31a
i32 topic = 0                                                    ; 0x43b31f-0x43b321
while topic < sx16(i16[root + 0x16]) (signed)     # the root's number of children: the 12 topics ; 0x43b365-0x43b36b
    u16[u32[root + 0xe] + topic * 28 + 0x18] = trunc16(topic)     # the topic's place among the root's children ; 0x43b323-0x43b32d
    i32 child = 0                                                ; 0x43b332-0x43b334
    while child < sx16(i16[u32[root + 0xe] + topic * 28 + 0x16]) (signed)     # the topic's number of children ; 0x43b351-0x43b362
        ptr children = u32[u32[root + 0xe] + topic * 28 + 0xe]     # the topic's first child entry ; 0x43b336-0x43b340
        u16[children + child * 28 + 0x18] = trunc16(child)     # the child's place among the topic's children ; 0x43b344-0x43b34b
        child = child + 1                                        ; 0x43b350
    end
    topic = topic + 1                                            ; 0x43b364
end
if u32[0x47fa80] != 0     # small-sprites flag                   ; 0x43b36d-0x43b374
    ptr technology_topic = 0x47f028     # topic 3, Technology (topics from 0x47efd4) ; 0x43b376
    i32 entry = 0                                                ; 0x43b37b-0x43b37d
    while entry < sx16(i16[technology_topic + 0x16]) (signed)     # the topic's number of children, 34 ; 0x43b390-0x43b396
        u32[u32[technology_topic + 0xe] + entry * 28 + 0x8] = 0     # no picture for this entry ; 0x43b37f-0x43b38b
        entry = entry + 1                                        ; 0x43b38f
    end
end
frame pop esi; pop ebx; ret                                      ; 0x43b398-0x43b39a
```
