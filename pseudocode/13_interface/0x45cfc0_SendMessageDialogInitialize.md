# 0x45cfc0 SendMessageDialogInitialize
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x45cfc0 |
| Name | SendMessageDialogInitialize |
| Range | 0x45cfc0-0x45d02e 110 sha256:db2afbd0b78a2b856abcb86f01f178a7bd19319ac25ab9ea053920d350153b1f |
| System | 13 |
| File | 13_interface/0x45cfc0_SendMessageDialogInitialize.md |
| Status | written |
| Build order | 1 |
| Tracker | 2018 |
| Rules | UI U6.3 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Send Message dialog 13600) |
| Returns | none (eax holds what the last call left) |
| Reads | 0x47fa78:ptr local player record (+ 0x38 i8 Send Message recipients, + 0x39 i8 Send Message type); 0x47fb74:u32 Send Message recipients mask (bit n = player n; read back); 0x4af3a8:i32 Send Message type shown (read back); 0x4a1908: Send Message custom text buffer (its address is passed to SetDlgItemTextA) |
| Writes | 0x47fb74:u32 Send Message recipients mask; 0x4af3a8:i32 Send Message type shown (-1 for a moment, then the type, set by 0x45ce94) |
| Random | none |
| Calls | 0x45ce94 SendMessageDialogTypeRadioSet; 0x45cef6 SendMessageDialogRecipientBoxesFill; 0x4659f5; 0x465a55; 0x441339 DialogPlaceCenteredUpperThird |
| Called by | 0x45d1d0 SendMessageDialogProcedure |
| Data | dialogs.json#dialogs.13600 |
| Tests |  |

## What it does

Initializes the Send Message dialog: it restores the last recipients and message type from the local player record, ticks the type and the recipient boxes, limits the text to 59 characters, fills it with the custom text buffer and places the dialog.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx ; 0x45cfc0-0x45cfc3
ptr dialog = argument 1     # window of the Send Message dialog (13600) ; 0x45cfc4
u32[0x47fb74] = sx8(i8[u32[0x47fa78] + 0x38])     # 0x47fb74 recipients mask (bit n = player n) from the local player record (0x47fa78) + 0x38 ; 0x45cfc7-0x45cfd0
i32[0x4af3a8] = sx8(i8[u32[0x47fa78] + 0x39])     # 0x4af3a8 message type shown, from the local player record + 0x39 ; 0x45cfd5-0x45cfde
i32 message_type = i32[0x4af3a8] ; 0x45cfe3
i32[0x4af3a8] = -1     # no type shown, so that the next call always ticks its button ; 0x45cfe8
SendMessageDialogTypeRadioSet 0x45ce94(dialog, message_type)     # also puts the type back into 0x4af3a8 ; 0x45cff2-0x45cff4
SendMessageDialogRecipientBoxesFill 0x45cef6(dialog, u32[0x47fb74]) ; 0x45cff9-0x45d000
SendDlgItemMessageA 0x4659f5(dialog, 8, 0xc5, 59, 0)     # EM_LIMITTEXT: edit control 8 takes at most 59 characters ; 0x45d005-0x45d011
SetDlgItemTextA 0x465a55(dialog, 8, 0x4a1908)     # Send Message custom text buffer: "Type custom messages here." until a custom text is sent ; 0x45d016-0x45d01e
DialogPlaceCenteredUpperThird 0x441339(dialog) ; 0x45d023-0x45d024
frame pop ebx; pop ebp; ret 4 ; 0x45d029-0x45d02b
```
