#include "../src/kernel.c"

int main(void) {
    static uint16_t screen[VGA_WIDTH * VGA_HEIGHT + 1];
    terminal_buffer = screen;
    screen[VGA_WIDTH * VGA_HEIGHT] = 42;
    kernel_main();
    if ((char)screen[0] != 'H' || (char)screen[VGA_WIDTH] != 'S') return 1;
    terminal_initialize();
    for (int i = 0; i < VGA_WIDTH; i++) terminal_putchar('x');
    if (terminal_row != 1 || terminal_column != 0) return 2;
    terminal_writestring("AB\rC");
    if ((char)screen[VGA_WIDTH] != 'C') return 3;
    for (int i = 0; i < VGA_HEIGHT - 1; i++) terminal_putchar('\n');
    if ((char)screen[0] != 'C' || terminal_row != 24) return 4;
    if ((char)screen[24*80] != ' ' || screen[25*80] != 42) return 5;
    return 0;
}
