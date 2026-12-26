#include <stddef.h>
#include <stdint.h>

#define VGA_WIDTH 80
#define VGA_HEIGHT 25
#define VGA_MEMORY (uint16_t*)0xB8000

size_t terminal_row = 0;
size_t terminal_column = 0;
uint8_t terminal_color = 0x0F;
volatile uint16_t* terminal_buffer = VGA_MEMORY;

void terminal_initialize(void) {
    terminal_row = terminal_column = 0;
    for (size_t y = 0; y < VGA_HEIGHT; y++) {
        for (size_t x = 0; x < VGA_WIDTH; x++) {
            const size_t index = y * VGA_WIDTH + x;
            terminal_buffer[index] = ' ' | terminal_color << 8;
        }
    }
}

static void next_line(void) {
    terminal_column = 0;
    if (++terminal_row < VGA_HEIGHT) return;
    for (size_t i = VGA_WIDTH; i < VGA_WIDTH * VGA_HEIGHT; ++i)
        terminal_buffer[i - VGA_WIDTH] = terminal_buffer[i];
    terminal_row = VGA_HEIGHT - 1;
    for (size_t i = 0; i < VGA_WIDTH; ++i)
        terminal_buffer[terminal_row * VGA_WIDTH + i] = ' ' | terminal_color << 8;
}

void terminal_putchar(char c) {
    if (c == '\n') { next_line(); return; }
    if (c == '\r') { terminal_column = 0; return; }
    terminal_buffer[terminal_row * VGA_WIDTH + terminal_column] =
        (uint8_t)c | terminal_color << 8;
    if (++terminal_column == VGA_WIDTH) next_line();
}

void terminal_writestring(const char* data) {
    for (size_t i = 0; data[i] != '\0'; i++)
        terminal_putchar(data[i]);
}

void kernel_main(void) {
    terminal_initialize();
    terminal_writestring("Hello, kernel World!\nSimpleOS ready");
}
