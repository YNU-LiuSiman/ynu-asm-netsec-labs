/*
 * 实验四 内容2：ARM 内联汇编统计并输出自己姓名拼音的字符个数
 * 姓名：廖川缘  学号：20241120161
 * 编译：arm-linux-gnueabihf-gcc -g -O0 -mcpu=cortex-a7 -static exp4_2_strlen.c -o exp4_2_strlen
 * 运行：qemu-arm ./exp4_2_strlen
 */
#include <stdio.h>

int main(void) {
    const char *pinyin = "liaochuanyuan";
    int len = 0;

    /* 使用 ARM32 内联汇编逐字节扫描字符串直至 '\0'，统计字符个数 */
    __asm__ __volatile__ (
        "mov r0, #0\n\t"              /* r0 = 字符计数器 len = 0 */
        "mov r1, %[str]\n\t"          /* r1 = 字符串首地址 */
        "1:\n\t"
        "ldrb r2, [r1], #1\n\t"       /* 读取 1 字节无符号字符到 r2，同时 r1++ */
        "cmp r2, #0\n\t"              /* 判断是否到达字符串结束符 '\0' */
        "beq 2f\n\t"                  /* 若为 0 则跳出循环 */
        "add r0, r0, #1\n\t"          /* len++ */
        "b 1b\n\t"                    /* 继续下一个字符 */
        "2:\n\t"
        "mov %[out_len], r0\n\t"      /* 保存结果到 C 变量 len */
        : [out_len] "=r" (len)
        : [str] "r" (pinyin)
        : "r0", "r1", "r2", "cc", "memory"
    );

    printf("姓名：廖川缘  学号：20241120161\n");
    printf("姓名拼音：\"%s\"\n", pinyin);
    printf("ARM 内联汇编统计字符个数：%d\n", len);
    return 0;
}
