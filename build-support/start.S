.set MAGIC, 0x1badb002
.set FLAGS, 0x00000003

.section .multiboot, "a"
.align 4
.long MAGIC
.long FLAGS
.long -(MAGIC + FLAGS)

.section .bss, "aw", @nobits
.align 16
stack_bottom:
.skip 16384
stack_top:

.section .text.start, "ax"
.code32
.global _start
.type _start, @function
_start:
    cli
    cld
    mov $stack_top, %esp
    xor %ebp, %ebp
    call kernel_main
1:  hlt
    jmp 1b
.size _start, . - _start

.section .note.GNU-stack, "", @progbits
