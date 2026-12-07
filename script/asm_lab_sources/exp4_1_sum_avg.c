/*
 * 实验四 内容1：ARM 内联汇编求 10 个带符号整数数组的累加和与平均值
 * 姓名：廖川缘  学号：20241120161
 * 编译：arm-linux-gnueabihf-gcc -g -O0 -mcpu=cortex-a7 -static exp4_1_sum_avg.c -o exp4_1_sum_avg
 * 运行：qemu-arm ./exp4_1_sum_avg
 */
#include <stdio.h>

int main(void) {
    int wx[10] = {18, -5, 32, -12, 45, 7, -20, 64, -9, 30};
    int n = 10;
    int sum = 0;
    int avg = 0;

    /* 使用 ARM32 (ARMv7-A) 扩展内联汇编计算累加和与整数平均值 */
    __asm__ __volatile__ (
        "mov r0, #0\n\t"              /* r0 = sum = 0 */
        "mov r1, %[ptr]\n\t"          /* r1 = &wx[0] */
        "mov r2, %[cnt]\n\t"          /* r2 = 循环计数器 n */
        "1:\n\t"
        "ldr r3, [r1], #4\n\t"        /* r3 = *r1; r1 += 4 (后变址寻址) */
        "add r0, r0, r3\n\t"          /* sum += wx[i] */
        "subs r2, r2, #1\n\t"         /* cnt-- 并更新条件标志位 */
        "bne 1b\n\t"                  /* 若 cnt != 0，继续循环 */
        "mov %[out_sum], r0\n\t"      /* 保存累加和 sum */
        "sdiv %[out_avg], r0, %[cnt]\n\t" /* 带符号整数除法 avg = sum / n */
        : [out_sum] "=&r" (sum), [out_avg] "=&r" (avg)
        : [ptr] "r" (wx), [cnt] "r" (n)
        : "r0", "r1", "r2", "r3", "cc", "memory"
    );

    printf("数组 wx[10] = {");
    for (int i = 0; i < n; i++) {
        printf("%d%s", wx[i], (i == n - 1) ? "}\n" : ", ");
    }
    printf("累加和 sum = %d\n", sum);
    printf("整数平均值 avg = %d (浮点平均值 = %.2f)\n", avg, (double)sum / n);
    return 0;
}
