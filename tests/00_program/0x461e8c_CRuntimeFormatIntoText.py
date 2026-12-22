# Formula of 0x461e8c, the Borland C runtime sprintf (routines.tsv: Status C runtime, no pseudocode file, no Arguments cell).
# cdecl: (buffer, format, arguments...). It writes a 0 at buffer[0] (0x461e92), then the format engine 0x462014 with the
# output routine 0x461e64 writes the text and its ending zero byte. Only the conversions the lot's callers use are
# modelled: %s, %d and %%. Used only through m.call by the formulas of its callers (it has no row to run on its own).
ADDRESS = 0x461e8c


def formula(m, buffer, format_address, *arguments):
    m.set_u8(buffer, 0)                                                              # 0x461e8f-0x461e92
    template = m.text(format_address)
    out, k, next_argument = [], 0, 0
    while k < len(template):
        ch = template[k]
        if ch != '%':
            out.append(ch)
            k += 1
            continue
        conversion = template[k + 1]
        k += 2
        if conversion == '%':
            out.append('%')
        elif conversion == 's':
            out.append(m.text(u32(arguments[next_argument])))
            next_argument += 1
        elif conversion == 'd':
            out.append('%d' % i32(arguments[next_argument]))
            next_argument += 1
        else:
            raise NotImplementedError('sprintf conversion %%%s is not modelled' % conversion)
    text = ''.join(out).encode('latin-1') + b'\0'
    for offset, byte in enumerate(text):
        m.set_u8(u32(buffer + offset), byte)
    return len(text) - 1                                                             # the count of characters
