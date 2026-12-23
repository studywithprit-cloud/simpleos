section .data
gdt_start:
    dq 0x0000000000000000 ; Null segment
    dq 0x00CF9A000000FFFF ; Code segment
    dq 0x00CF92000000FFFF ; Data segment
gdt_end:

gdt_descriptor:
    dw gdt_end - gdt_start - 1
    dd gdt_start

section .text
global load_gdt
load_gdt:
    lgdt [gdt_descriptor]
    ret
