# 0x44554e ReceiveSessionDisconnected
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x44554e |
| Name | ReceiveSessionDisconnected |
| Range | 0x44554e-0x4455ad 95 sha256:d57c33867dce1b27cfb830d61d439e785bb0733f86123bf38a2b8418561cc84d |
| System | 2 |
| File | 02_turn_flow/0x44554e_ReceiveSessionDisconnected.md |
| Status | written |
| Build order | 22 |
| Tracker | 1494;104 |
| Rules | T7; T8 |
| Arguments | stdcall ret 4; command_record:ptr@[ebp+8] (the received command 2 record; + 0x14 u16 session number of the disconnected session) |
| Returns | none |
| Reads | 0x4a1a08:ptr text 'Session #%d disconnected.'; 0x480278:text 'Player Disconnected' (the address is used as a number, the box caption); 0x4dd8c4:u32 main window; 0x47fab8:i32 host player; 0x4dd920:u32 local player; command_record + 0x14 (u16 session number) |
| Writes | none (0x44552e writes) |
| Random | none |
| Calls | 0x461e8c; 0x465959; 0x44552e SendColonyLeavesGame |
| Called by | 0x44717a ReceivedCommandApply |
| Data | strings.json#tables.string_pointers; strings.json#tables.code_literals |
| Tests |  |

## What it does

Receiver of command 2, which never runs: the dispatcher 0x447134 returns for type 2 before the queue (0x44713a-0x447152), and the receiver 0x44717a is fed only from that queue (0x447171, 0x446c26). As written it shows the box 'Player Disconnected', 'Session #N disconnected.' with Yes and No buttons (the answer is not used), with N the record's 16-bit value + 0x14; then the host removes colony N - 1 and any other machine removes the host's colony (0x47fab8), each only when that number is 0 or more, through the command 13 sender 0x44552e (broadcast, then removal here).

## Pseudocode

```
frame push ebp; mov ebp, esp; add esp, -0x40; push ebx           ; 0x44554e-0x445554
ptr command_record = argument 1     # the received command 2 record ; 0x445555
u32 session_number = zx16(u16[command_record + 0x14])     # the disconnected session's number ; 0x445558
# text: a 64-byte buffer at local_0x40
call 0x461e8c(address of text, u32[0x4a1a08], session_number)     # C runtime sprintf with 'Session #%d disconnected.'; cdecl, add esp 0xc ; 0x44555c-0x44556c
MessageBoxA 0x465959(u32[0x4dd8c4], address of text, 0x480278, 4)     # main window; caption 'Player Disconnected'; 4 = Yes and No buttons; the answer is not used ; 0x44556f-0x445580
i32 player = u32[0x47fab8]     # the host player                 ; 0x445585
if player == u32[0x4dd920]     # the host is the local player   ; 0x44558a-0x445590
    player = session_number - 1                                  ; 0x445592-0x445595
else
    player = u32[0x47fab8]     # read again: the host player     ; 0x445597
if player >= 0 (signed)                                          ; 0x44559c-0x44559e
    SendColonyLeavesGame 0x44552e(player)                        ; 0x4455a0-0x4455a1
frame pop ebx; mov esp, ebp; pop ebp; ret 4                      ; 0x4455a6-0x4455aa
```
