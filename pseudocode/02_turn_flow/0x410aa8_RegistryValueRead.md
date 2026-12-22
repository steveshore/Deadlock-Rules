# 0x410aa8 RegistryValueRead
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410aa8 |
| Name | RegistryValueRead |
| Range | 0x410aa8-0x410aff 87 sha256:f9f09e80259749381475e04032d75e37d8cfeff50dc26ea6678da1094490d5d3 |
| System | 2 |
| File | 02_turn_flow/0x410aa8_RegistryValueRead.md |
| Status | written |
| Build order | 0 |
| Tracker | 435 |
| Rules |  |
| Arguments | stdcall ret 0x14; root:u32@[ebp+8] (open key handle, such as 0x80000002 HKEY_LOCAL_MACHINE); subkey:ptr@[ebp+0xc] (text); value_name:ptr@[ebp+0x10] (text); buffer:ptr@[ebp+0x14]; size:ptr@[ebp+0x18] (u32 size of the buffer in bytes, set to the bytes read) |
| Returns | i32@eax 0 when the value was read and the key closed, else the Windows error code of RegOpenKeyExA or RegQueryValueExA |
| Reads | none |
| Writes | buffer (the value's bytes); size (the bytes read) |
| Random | none |
| Calls | 0x465acd; 0x465ac7; 0x465ac1 |
| Called by | 0x410aff SetupStateNineteenMplayerLaunch |
| Data | none |
| Tests |  |

## What it does

Opens the registry key root\subkey for reading (KEY_QUERY_VALUE), reads the named value into the buffer and closes the key; returns 0 on success, else the error code of the step that failed (the key is closed after a failed read).

## How it is used

Called by setup state 19 0x410aff on the game master to read DEADLOCK_OPTIONS (68 bytes) from HKEY_LOCAL_MACHINE\Software\Mpath\Mplayer\TEMP.

## Pseudocode

```
frame push ebp; mov ebp, esp; push ecx; push ebx                 ; 0x410aa8-0x410aac
u32 key = local_0x4     # handle of the opened key; its address is pushed ; 0x410aad-0x410ab0
i32 result = RegOpenKeyExA 0x465acd(argument 1 root key, argument 2 subkey text, 0, 1 KEY_QUERY_VALUE, address of key) ; 0x410ab1-0x410abb
if result == 0     # opened                                      ; 0x410ac0-0x410ac4
    result = RegQueryValueExA 0x465ac7(key, argument 3 value name, 0, 0 no type wanted, argument 4 buffer, argument 5 address of the size) ; 0x410ac6-0x410ad6
    if result != 0     # not read                                ; 0x410adb-0x410adf
        RegCloseKey 0x465ac1(key)     # its result is dropped; result keeps the RegQueryValueExA error ; 0x410ae1-0x410ae9
    else
        result = RegCloseKey 0x465ac1(key)     # the test at 0x410af5 sets flags nothing reads ; 0x410aeb-0x410af5
    end
end
return result     # 0 when the value was read and the key closed, else a Windows error code ; 0x410af7
frame pop ebx; pop ecx; pop ebp; ret 0x14                        ; 0x410af9-0x410afc
```
