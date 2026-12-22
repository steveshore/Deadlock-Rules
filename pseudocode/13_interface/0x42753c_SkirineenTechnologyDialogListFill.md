# 0x42753c SkirineenTechnologyDialogListFill
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x42753c |
| Name | SkirineenTechnologyDialogListFill |
| Range | 0x42753c-0x4275c8 140 sha256:131990124295fefe144d88f894b61101bd00f7a84736764aa6b9bda903a3aea4 |
| System | 13 |
| File | 13_interface/0x42753c_SkirineenTechnologyDialogListFill.md |
| Status | written |
| Build order | 0 |
| Tracker | 880 |
| Rules | Formulas 14 |
| Arguments | stdcall ret 4; dialog:ptr@[ebp+8] (window of the Skirineen technology dialog, template 10250 with procedure 0x4279cc) |
| Returns | none (eax holds SendDlgItemMessageA's result) |
| Reads | 0x4bf7dc:u32 technology offer list (8-byte entries: technology +0, price +4; at most 16); 0x4bf85c:i32 technology offer count; 0x498bf8:ptr technology table + 0x14 name string of a technology (40-byte records); 0x4a149c:ptr offer row format "%s @ %d credits" |
| Writes | none |
| Random | none |
| Calls | 0x465a61; 0x465a73; 0x461e8c; 0x4659f5 |
| Called by | 0x42777d SkirineenTechnologyDialogInitialize |
| Data | technologies.csv; strings.json |
| Tests |  |

## What it does

Empties list 6 of the Skirineen technology dialog (LB_RESETCONTENT), adds one row "<name> @ <price> credits" per entry of the offer list in list order (sprintf into an 80-byte buffer, LB_ADDSTRING), then selects the first row (LB_SETCURSEL 0). The price shown is the one stored in the offer entry.

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x50; push ebx, esi, edi ; 0x42753c-0x427544
ptr dialog = argument 1     # the Skirineen technology dialog's window ; 0x427545
ptr list_window = GetDlgItem 0x465a61(dialog, 6)     # list 6, the offer list ; 0x427548-0x42754b
SendMessageA 0x465a73(list_window, 0x184 LB_RESETCONTENT, 0, 0) ; 0x427550-0x42755a
i32 offer = 0                                                   ; 0x42755f
ptr entry = 0x4bf7dc + offer * 8     # technology offer list: 8-byte entries, technology then price ; 0x427561-0x427566
while offer < i32[0x4bf85c] technology_offer_count (signed)     # tested before each pass: the code jumps to the test first ; 0x42756c, 0x4275a6-0x4275ac
    i32 technology = i32[entry + 0]                             ; 0x427571
    # u8 text[80] at local_0x50, and the format u32[0x4a149c] points to "%s @ %d credits"
    sprintf 0x461e8c(address of text, u32[0x4a149c] offer_text_format, u32[0x498bf8 + technology * 40] technology_name, i32[entry + 4] price)     # cdecl, 16 bytes removed ; 0x42756e, 0x427573-0x42758c
    SendDlgItemMessageA 0x4659f5(dialog, 6, 0x180 LB_ADDSTRING, 0, address of text) ; 0x42758f-0x42759d
    offer = offer + 1                                           ; 0x4275a2
    entry = entry + 8                                           ; 0x4275a3
end
SendDlgItemMessageA 0x4659f5(dialog, 6, 0x186 LB_SETCURSEL, 0, 0)     # selects the first row ; 0x4275ae-0x4275ba
frame pop edi, esi, ebx; mov esp, ebp; pop ebp; ret 4           ; 0x4275bf-0x4275c5
```
