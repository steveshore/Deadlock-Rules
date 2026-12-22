# Formula of 0x45f4c4, the Borland C runtime strncpy (routines.tsv: Status C runtime, no pseudocode file, no Arguments cell).
# cdecl: (destination, source, count). Read from the code (d.sh func 0x45f4c4): strlen 0x45f3e4, memcpy 0x45f2dc,
# memset 0x45f34c, written here in place. Used only through m.call by the formulas of its callers.
ADDRESS = 0x45f4c4


def formula(m, destination, source, count):
    length = 0                                                                       # 0x45f4d0-0x45f4d7 strlen(source)
    while m.u8(u32(source + length)) != 0:
        length += 1
    if length > u32(count):                                                          # 0x45f4d9-0x45f4dc (unsigned, jbe)
        for k in range(u32(count)):                                                  # 0x45f4de-0x45f4e9 memcpy(destination, source, count)
            m.set_u8(u32(destination + k), m.u8(u32(source + k)))
    else:
        for k in range(length):                                                      # 0x45f4ee-0x45f4f6 memcpy(destination, source, length)
            m.set_u8(u32(destination + k), m.u8(u32(source + k)))
        for k in range(u32(count) - length):                                         # 0x45f4f9-0x45f509 memset(destination + length, 0, count - length)
            m.set_u8(u32(destination + length + k), 0)
    return destination                                                               # 0x45f50c
