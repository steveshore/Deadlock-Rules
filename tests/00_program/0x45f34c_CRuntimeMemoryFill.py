# Formula of 0x45f34c, the C runtime's memory fill (memset), written from its code (d.sh func 0x45f34c):
# its routines.tsv row (System 0, C runtime) has no name, no pseudocode file and an empty Arguments cell,
# so this file is not run on its own; it is here for the callers' m.call (cdecl: destination, value, count).
ADDRESS = 0x45f34c
KEEP = 0


def formula(m, destination, value, count):
    destination = u32(destination)
    count = u32(count)                                               # 0x45f361 ecx = argument 3
    byte = value & 0xff                                              # 0x45f353 al = argument 2
    word = byte * 0x01010101                                         # 0x45f356-0x45f35e the byte in all four bytes of eax
    for k in range(count >> 2):                                      # 0x45f364-0x45f36b rep stosd, count / 4 times
        m.set_u32(destination + 4 * k, word)
    rest = destination + 4 * (count >> 2)
    for k in range(count & 3):                                       # 0x45f36d-0x45f372 rep stosb, count & 3 times
        m.set_u8(rest + k, byte)
    return destination                                               # 0x45f374 eax = argument 1


def cases(random, runs):
    # not run on its own: the Arguments cell of its row is empty, so the harness would pass no arguments
    return iter(())
