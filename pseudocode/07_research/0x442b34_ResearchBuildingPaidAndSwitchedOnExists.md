# 0x442b34 ResearchBuildingPaidAndSwitchedOnExists
<!-- fact table made by rewrite/tools/pseudocode.py from routines.tsv; edit routines.tsv, not this table -->
| Field | Value |
| --- | --- |
| Address | 0x442b34 |
| Name | ResearchBuildingPaidAndSwitchedOnExists |
| Range | 0x442b34-0x442b65 49 sha256:b94df394bfe8413e99a068a0d9d0a4fd984240b45711007770fee1b711a191b0 |
| System | 7 |
| File | 07_research/0x442b34_ResearchBuildingPaidAndSwitchedOnExists.md |
| Status | written |
| Build order | 0 |
| Tracker | 1422 |
| Rules | F24.2 |
| Arguments | cdecl; none |
| Returns | i32@eax 1 when some building record is a lab with all its materials received and switched on, else 0 |
| Reads | 0x521e3e building records (1,000 of 0x114 bytes; the start address is used as a number), + 0x2 (u16 flags: 0x2 all materials received, 0x4 switched on), + 0x5 (i8 family, 5 labs); 0x56545e: end of the building records (the address is used as a number) |
| Writes | none |
| Random | none |
| Calls | none |
| Called by | 0x442b65 ResearchAutomaticChoice |
| Data | buildings.csv |
| Tests |  |

## What it does

Walks all 1,000 building records in array order and returns 1 at the first one of family 5 (University, Tech Lab, Collective Tech Lab) whose flags 16-bit value has both 0x2 (all materials received) and 0x4 (switched on); returns 0 when there is none. The owner is not looked at.

## Pseudocode

```
ptr building = 0x521e3e     # first of the 1,000 building records of 0x114 (276) bytes  ; 0x442b34
while building < 0x56545e (unsigned)     # end of the building records; the jump at 0x442b39 enters the loop at this test  ; 0x442b39, 0x442b5b-0x442b60
    if sx8(i8[building + 5]) == 5     # family 5: labs (University, Tech Lab, Collective Tech Lab)  ; 0x442b3b-0x442b42
        u16 flags = u16[building + 2]     # replaces only the low 16 bits of edx; the high 16 bits are 0 from the family 5 above  ; 0x442b44
        if (flags & 6) == 6     # 0x2 all materials received and 0x4 switched on  ; 0x442b48-0x442b4e
            i32 result = 1                                                 ; 0x442b50
            return 1                                             ; 0x442b55
            frame ret     # returns result 1                               ; 0x442b55
        end
    end
    building = building + 0x114                                            ; 0x442b56
end
result = 0                                                                 ; 0x442b62
return 0                                                         ; 0x442b64
frame ret     # returns result 0                                           ; 0x442b64
```
