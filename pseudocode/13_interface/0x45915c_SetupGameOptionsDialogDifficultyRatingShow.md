# 0x45915c SetupGameOptionsDialogDifficultyRatingShow
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45915c |
| Name | SetupGameOptionsDialogDifficultyRatingShow |
| Range | 0x45915c-0x459273 279 sha256:291048a61ee4bdfb0f04056314c98769a88be3163fe790d1e01f0738cdd4faff |
| System | 13 |
| File | 13_interface/0x45915c_SetupGameOptionsDialogDifficultyRatingShow.md |
| Status | written |
| Build order | 0 |
| Tracker | 1949 |
| Rules | F18.1 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (the Game Options dialog window) |
| Returns | none (eax holds what SetDlgItemTextA returned) |
| Reads | 0x47fb48:i32 player count; 0x4af088:i32 victory choice index; 0x4af0a4:i16 Difficulty Rating term by victory choice (5 values: 0, 10, 25, 20, 10); 0x47fb5c:u8 computer flags, bytes 0x47fb5c and 0x47fb5d (0x8 -20% production, 0x20 AI doesn't research techs, 0x40 computers ally vs. humans, 0x80 extra starting resources, 0x100 +20% production, 0x200 start with extra people, 0x400 orbital surveillance, 0x800 start with technology); 0x47fb54:u32 Fast Production option; 0x4a143c:ptr format text "Current Difficulty Rating\n\n%d%%" |
| Writes | none (the 128-byte text is a local) |
| Random | none |
| Calls | 0x461e8c; 0x465a55 |
| Called by | 0x459273 SetupGameOptionsDialogInitialize; 0x45957c SetupGameOptionsDialogCommand |
| Data | setup.json#tables.difficulty_rating_victory; strings.json#tables.string_pointers; dialogs.json |
| Tests |  |

## What it does

Works out the Current Difficulty Rating and shows it in control 62 of the Game Options dialog: 5 x player count + the victory choice's term (0, 10, 25, 20, 10) - 5; + 5 each for the computer flags 0x200, 0x80 and 0x400; + 10 each for 0x100, 0x800 and 0x40; - 5 for 0x8, - 10 for 0x20, - 5 for Fast Production; then held to 0 to 100 (signed), formatted by sprintf 0x461e8c as "Current Difficulty Rating" and the number with a percent sign. The rating is shown only and kept nowhere.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x8c; push ebx       ; 0x45915c-0x459165
ptr rating_address = ebp - 4     # where the rating below is kept ; 0x459166
ptr computer_flags = 0x47fb5c     # computer flags (Custom Difficulty bits) ; 0x459169
i32 rating = u32[0x47fb48] * 5 + sx16(i16[0x4af0a4 + u32[0x4af088] * 2]) - 5     # 5 x player count + the term of the victory choice (0, 10, 25, 20, 10) - 5 ; 0x45916e-0x45918a
i32 term = 5                                                 ; 0x45918c
if (u8[computer_flags + 1] & 0x2) == 0, term = term - 5     # flag 0x200 Start with extra people ; 0x459191-0x459197
rating = rating + term                                       ; 0x45919a
term = 5                                                     ; 0x45919c
if (u8[computer_flags] & 0x80) == 0, term = term - 5     # flag 0x80 Extra Starting Resources ; 0x4591a1-0x4591a6
rating = rating + term                                       ; 0x4591a9
term = 5                                                     ; 0x4591ab
if (u8[computer_flags + 1] & 0x4) == 0, term = term - 5     # flag 0x400 Have Orbital Surveillance ; 0x4591b0-0x4591b6
rating = rating + term                                       ; 0x4591b9
term = 10                                                    ; 0x4591bb
if (u8[computer_flags + 1] & 0x1) == 0, term = term - 10     # flag 0x100 +20% production ; 0x4591c0-0x4591c6
rating = rating + term                                       ; 0x4591c9
term = 10                                                    ; 0x4591cb
if (u8[computer_flags + 1] & 0x8) == 0, term = term - 10     # flag 0x800 Start with Technology ; 0x4591d0-0x4591d6
rating = rating + term                                       ; 0x4591d9
term = 10                                                    ; 0x4591db
if (u8[computer_flags] & 0x40) == 0, term = term - 10     # flag 0x40 Computers Ally vs. Humans ; 0x4591e0-0x4591e5
rating = rating + term                                       ; 0x4591e8
term = -5                                                    ; 0x4591ea
if (u8[computer_flags] & 0x8) == 0, term = term + 5     # flag 0x8 -20% production ; 0x4591ef-0x4591f4
rating = rating + term                                       ; 0x4591f7
term = -10                                                   ; 0x4591f9
if (u8[computer_flags] & 0x20) == 0, term = term + 10     # flag 0x20 AI doesn't research techs ; 0x4591fe-0x459203
rating = rating + term                                       ; 0x459206
if u32[0x47fb54] != 0, rating = rating - 5     # Fast Production option ; 0x459208-0x459211
i32 lowest = 0                                               ; 0x459214-0x459216
if lowest > rating (signed), rating = lowest     # the larger of 0 and the rating ; 0x459219-0x459229
i32 highest = 100                                            ; 0x45922b
if highest < rating (signed), rating = highest     # the smaller of 100 and the rating ; 0x459232-0x459242
call 0x461e8c(address of text, u32[0x4a143c], rating)     # sprintf; format "Current Difficulty Rating\n\n%d%%"; text is 128 bytes at [ebp - 0x8c]; the caller removes 12 bytes ; 0x459244-0x459258
SetDlgItemTextA 0x465a55(argument 1, 0x3e, address of text)     # dialog, control 62 ; 0x45925b-0x459267
frame pop ebx; mov esp, ebp; pop ebp; ret 4                  ; 0x45926c-0x459270
```
