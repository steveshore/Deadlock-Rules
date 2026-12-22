# Formula of 0x45f2dc, the C runtime's memory copy (memcpy), written from its code (d.sh func 0x45f2dc):
# its routines.tsv row (System 0, C runtime) has no name, no pseudocode file and an empty Arguments cell,
# so this file is not run on its own; it is here for the callers' m.call (cdecl: destination, source, count).
# The copy goes forward, four bytes at a time, then the last count & 3 bytes (rep movsd, rep movsb).
ADDRESS = 0x45f2dc
KEEP = 0


def formula(m, destination, source, count):
    destination, source, count = u32(destination), u32(source), u32(count)   # 0x45f2e1-0x45f2e9
    for k in range(count >> 2):                                      # 0x45f2ec-0x45f2f3 rep movsd, count / 4 times
        m.set_u32(destination + 4 * k, m.u32(source + 4 * k))
    done = 4 * (count >> 2)
    for k in range(count & 3):                                       # 0x45f2f5-0x45f2fa rep movsb, count & 3 times
        m.set_u8(destination + done + k, m.u8(source + done + k))
    return destination                                               # 0x45f2e4 eax = argument 1


def cases(random, runs):
    # not run on its own: the Arguments cell of its row is empty, so the harness would pass no arguments
    return iter(())
