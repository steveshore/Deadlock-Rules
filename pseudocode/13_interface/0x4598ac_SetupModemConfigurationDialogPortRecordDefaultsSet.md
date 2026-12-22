# 0x4598ac SetupModemConfigurationDialogPortRecordDefaultsSet
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x4598ac |
| Name | SetupModemConfigurationDialogPortRecordDefaultsSet |
| Range | 0x4598ac-0x45995e 178 sha256:f160fed66ff2a05bcfe3d23c04e892cb6f03221f0e1c6f1c5f754a702012a65e |
| System | 13 |
| File | 13_interface/0x4598ac_SetupModemConfigurationDialogPortRecordDefaultsSet.md |
| Status | written |
| Build order | 0 |
| Tracker | 1953 |
| Rules | UI U6.5 |
| Arguments | stdcall ret 8; port:i32@[ebp+8] (0 to 3 = COM 1 to COM 4); old_set_flag:u32@[ebp+0xc] (the port's set flag before the call) |
| Returns | none (eax holds the last address written) |
| Reads | 0x4af0b0:u32 keep table of the set flags, one per port (0, 1, 0, 0; never written); 0x57ebd8:ptr modem records of the network library (0x314 bytes each); 0x4af0d4:text "AT&F&D2"; 0x4af0db:u8 the ending 0 of that text; 0x4af0dc:text "ATDT"; 0x4af0e1:text "ATA" |
| Writes | 0x4af0c0:u32 port set flags, one per port; modem record of the port: + 0x278 u32 rate (1), + 0x284 u32 connect mode (2), + 0x294 Init text, + 0x2b4 Answer text, + 0x2d4 Number To Call (one byte 0), + 0x2f4 Dial text |
| Random | none |
| Calls | none |
| Called by | 0x459a6f SetupModemConfigurationDialogInitialize |
| Data | dialogs.json#dialogs.9100 |
| Tests |  |

## What it does

Fills one COM port's modem record with the defaults of Modem/Serial Link Configuration (9100): 9600, Direct Connect, Init "AT&F&D2", Dial "ATDT", Answer "ATA" and an empty number. It sets the port's set flag to argument 2 AND the table 0x4af0b0 (0, 1, 0, 0), so only COM 2 can keep a flag.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ebx; push esi; push edi       ; 0x4598ac-0x4598b1
i32 port = argument 1     # 0 to 3 = COM 1 to COM 4              ; 0x4598b2
ptr modem_records_cell = 0x57ebd8     # the cell that holds the address of the network library's modem records; read again for each field ; 0x4598b5
u32[0x4af0c0 + port * 4] port_set = u32[0x4af0b0 + port * 4] & argument 2     # the table 0x4af0b0 holds 0, 1, 0, 0: only COM 2 keeps bit 0 of its old flag ; 0x4598ba-0x4598c4
u32[u32[modem_records_cell] + port * 0x314 + 0x284] connect_mode = 2     # Direct Connect (0 Call on Modem, 1 Answer Modem) ; 0x4598cb-0x4598d3
u32[u32[modem_records_cell] + port * 0x314 + 0x278] rate = 1     # 9600 (0 to 7: 2400, 9600, 14400, 19200, 28800, 38400, 57600, 115200) ; 0x4598de-0x4598e6
copy 8 bytes from 0x4af0d4 "AT&F&D2" to u32[modem_records_cell] + port * 0x314 + 0x294     # Init text with its ending 0 ; 0x4598f1-0x45990a
copy 5 bytes from 0x4af0dc "ATDT" to u32[modem_records_cell] + port * 0x314 + 0x2f4     # Dial text with its ending 0 ; 0x45990b-0x459924
copy 4 bytes from 0x4af0e1 "ATA" to u32[modem_records_cell] + port * 0x314 + 0x2b4     # Answer text with its ending 0 ; 0x459925-0x45993d
u8[u32[modem_records_cell] + port * 0x314 + 0x2d4] = u8[0x4af0db]     # Number To Call: the one byte 0 that ends "AT&F&D2", so an empty text ; 0x45993e-0x459956
frame pop edi; pop esi; pop ebx; pop ebp; ret 8                  ; 0x459957-0x45995b
```
