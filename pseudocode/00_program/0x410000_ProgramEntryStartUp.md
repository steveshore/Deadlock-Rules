# 0x410000 ProgramEntryStartUp
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x410000 |
| Name | ProgramEntryStartUp |
| Range | 0x410000-0x41006e 110 sha256:30364df387d06ee1c7a09be726c2a38cd8269736a7f90df79d6e202df650017b |
| System | 0 |
| File | 00_program/0x410000_ProgramEntryStartUp.md |
| Status | written |
| Build order | 0 |
| Tracker | 2497 |
| Rules |  |
| Arguments | cdecl; none (Windows jumps here; the routine never returns) |
| Returns | none (it never returns) |
| Reads | 0x470059:u32 a value of the runtime library's start-up (0 in the file); 0x47002c:module table of the runtime library (address passed only); 0x4b4244:start of the uninitialized data area (address used as a number); 0x57fc84:end of the uninitialized data area (address used as a number); fs:[4]:ptr the thread's stack base, and the two 32-bit values at stack base - 8 and - 4 |
| Writes | 0x47005d:u32 the value of 0x470059 x 4; 0x4b4244-0x57fc84:u8 the uninitialized data area, all set to 0; 0x470061:u32 the value at stack base - 8; 0x470065:u32 the value at stack base - 4; 0x57f830:ptr stack base - 4 (runtime library); 0x47006a:u32 module handle of the program; the stack pointer (lowered to stack base - 8 when above it) |
| Random | none |
| Calls | 0x460feb; 0x4658bd; jmp 0x465198 |
| Called by | entry point |
| Data | none |
| Tests |  |

## What it does

The program's entry point (Borland C runtime start-up): it fills the data area 0x4b4244 up to 0x57fc84 with 0, keeps two 32-bit values from the top of the thread's stack, the stack base less 4 and the module handle in runtime cells, and starts the exception-handling part of the runtime (0x460feb(0)). It then jumps to the C runtime's program start 0x465198 with the module table 0x47002c.

## How it is used

Windows starts the program here (the PE entry point); it never returns, as 0x465198 runs the C runtime start-up and then the program's main routine.

## Pseudocode

```
u32[0x47005d] run_time_value_times_four = u32[0x470059] << 2 (wraps)     # 0x470059 is 0 in the file and nothing writes it; nothing else names 0x47005d ; 0x410000-0x410008
# clear the uninitialized data area: every cell that has no value in the file starts at 0
if 0x57fc84 > 0x4b4244 (unsigned)     # end and start of the area: always true ; 0x41000d-0x41001d
    fill the 0xcba40 bytes 0x4b4244 up to 0x57fc84 with 0     # rep stosb, direction flag cleared; edi and ecx are saved on the stack around it ; 0x41001f-0x410022
end
# the stack places restore edi and ecx; then the thread's stack is measured
restore ecx and edi                                          ; 0x410024-0x410025
ptr stack_base = u32[fs:4]     # thread information block + 4: the highest address of the thread's stack ; 0x410026
u32[0x470061] = u32[stack_base - 8]     # a 32-bit value the runtime library left near the top of the stack; nothing else names the cell ; 0x41002c-0x41002f
u32[0x470065] = u32[stack_base - 4]     # the same for the next 32-bit value ; 0x410034-0x410037
u32[0x57f830] = stack_base - 4     # used by the runtime library only ; 0x41003c-0x41003f
if stack_base - 8 < esp (unsigned)                           ; 0x410045-0x41004a
    esp = stack_base - 8     # the stack pointer is lowered  ; 0x41004c
end
call 0x460feb(0)     # C runtime: exception-handling start-up; cdecl, pop ecx removes the argument ; 0x41004e-0x410055
u32[0x47006a] module_handle = GetModuleHandleA 0x4658bd(0)     # the program's own module ; 0x41005b-0x410062
return call 0x465198(0x47002c)     # tail jump into the C runtime's program start; the pushed 0 stands in the place of a return address, so argument 1 is the module table 0x47002c (its + 0x1c holds the main routine 0x442dd1); it never returns ; 0x410056, 0x410067-0x410069
```
