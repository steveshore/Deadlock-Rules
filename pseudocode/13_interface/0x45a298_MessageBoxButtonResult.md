# 0x45a298 MessageBoxButtonResult
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45a298 |
| Name | MessageBoxButtonResult |
| Range | 0x45a298-0x45a30b 115 sha256:9b917799ac2ab6e9327ad63b4240e127aacb8dff70b4accc424136b1bf8085cf |
| System | 13 |
| File | 13_interface/0x45a298_MessageBoxButtonResult.md |
| Status | written |
| Build order | 0 |
| Tracker | 1960 |
| Rules | UI U8.1 |
| Arguments | stdcall ret 8; dialog:ptr@[ebp+8] (the message box); position:i32@[ebp+0xc] (0 control 9, 1 control 2, 2 control 1) |
| Returns | i32@eax the result of the clicked button: 1 or 2 for buttons 4, 6 and 0x18; else 9 Advice, 2 Cancel, 1 OK, 7 No or 6 Yes; -1 when the buttons value has no set bit at that position |
| Reads | 0x4af120:u32 message box button table + 4 result (five 12-byte records from 0x4af11c, one per bit of the buttons value); message box record + 0xc i32 buttons |
| Writes | none |
| Random | none |
| Calls | 0x465935 |
| Called by | 0x45a458 MessageBoxCommand |
| Data | dialogs.json#message_box |
| Tests |  |

## What it does

Gives a message box's result for a clicked button from the buttons value in the box's record: 4 always gives 1; 6 and 0x18 give 1 for control 1 (OK or Yes) and 2 for any other (Cancel or No). Any other value gives the result of the set bit whose place among the set bits equals the position, or -1 when there is none.

## Pseudocode

```
frame push ebp; mov ebp, esp; push esi                           ; 0x45a298-0x45a29b
i32 position = argument 2     # 0 control 9, 1 control 2, 2 control 1 ; 0x45a29c
ptr box_record = GetWindowLongA 0x465935(argument 1, -21)     # the window's user data: the record of MessageBoxShow 0x45a5fc ; 0x45a29f-0x45a2a4
i32 buttons = i32[box_record + 0xc]                              ; 0x45a2a9
i32 set_bits_seen = 0                                            ; 0x45a2ac
if buttons == 4     # OK alone                                   ; 0x45a2ae-0x45a2b1
    return 1                                                     ; 0x45a2b3-0x45a2b8
end
if buttons == 6     # Cancel and OK                              ; 0x45a2ba-0x45a2bd
    if position == 2, return 1     # control 1, OK               ; 0x45a2bf-0x45a2c7
    return 2     # any other position                            ; 0x45a2c9-0x45a2ca
end
if buttons == 0x18     # No and Yes                              ; 0x45a2cc-0x45a2cf
    if position == 2, return 1     # control 1, Yes              ; 0x45a2d1-0x45a2d9
    return 2     # any other position                            ; 0x45a2db-0x45a2dc
end
i32 bit = 0                                                      ; 0x45a2de
while bit < 5 (signed) and buttons != 0     # tested before each pass; the jump at 0x45a2e0 enters the loop at this test ; 0x45a2e0, 0x45a2fa-0x45a301
    if (buttons & 1) != 0                                        ; 0x45a2e2-0x45a2e4
        if position == set_bits_seen                             ; 0x45a2e6-0x45a2e8
            return u32[0x4af120 + bit * 12]     # the bit's result: 9 Advice, 2 Cancel, 1 OK, 7 No, 6 Yes ; 0x45a2ea-0x45a2f4
        end
        set_bits_seen = set_bits_seen + 1                        ; 0x45a2f6
    end
    bit = bit + 1                                                ; 0x45a2f7
    buttons = buttons >> 1 (signed, rounds toward minus infinity) ; 0x45a2f8
end
return -1     # no set bit at that position                      ; 0x45a303
frame pop esi; pop ebp; ret 8                                    ; 0x45a306-0x45a308
```
