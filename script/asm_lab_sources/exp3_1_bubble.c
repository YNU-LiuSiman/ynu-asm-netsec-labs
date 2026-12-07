/*
 * 实验三 内容1：gcc AT&T 内联汇编实现冒泡排序算法（10个带符号整数）
 * 姓名：廖川缘  学号：20241120161
 */
#include <stdio.h>

int main(void) {
    int wx[10] = {42, -7, 19, 0, -23, 88, 5, 16, -1, 31};
    int n = 10;

    printf("排序前数组 wx: ");
    for (int i = 0; i < n; i++) {
        printf("%d%s", wx[i], (i == n - 1) ? "\n" : ", ");
    }

    /* 使用 gcc AT&T 扩展内联汇编实现升序冒泡排序 */
    __asm__ __volatile__ (
        "movl %[cnt], %%ecx\n\t"          /* ecx = n (外层循环边界) */
        "decl %%ecx\n\t"                  /* ecx = n - 1 */
        "outer_loop:\n\t"
        "cmpl $0, %%ecx\n\t"              /* 若 ecx <= 0，排序完成 */
        "jle sort_done\n\t"
        "xorl %%edx, %%edx\n\t"           /* edx = j = 0 (内层循环索引) */
        "inner_loop:\n\t"
        "cmpl %%ecx, %%edx\n\t"           /* 比较 j 与外层边界 ecx */
        "jge next_outer\n\t"
        "movl (%[arr], %%rdx, 4), %%eax\n\t"   /* eax = wx[j] */
        "movl 4(%[arr], %%rdx, 4), %%ebx\n\t"  /* ebx = wx[j+1] */
        "cmpl %%ebx, %%eax\n\t"           /* 比较 wx[j] 与 wx[j+1] (AT&T: 源在前, 目的在后) */
        "jle no_swap\n\t"                 /* 若 wx[j] <= wx[j+1] 则不交换 */
        "movl %%ebx, (%[arr], %%rdx, 4)\n\t"   /* wx[j] = ebx */
        "movl %%eax, 4(%[arr], %%rdx, 4)\n\t"  /* wx[j+1] = eax */
        "no_swap:\n\t"
        "incl %%edx\n\t"                  /* j++ */
        "jmp inner_loop\n\t"
        "next_outer:\n\t"
        "decl %%ecx\n\t"                  /* 外层边界减 1 */
        "jmp outer_loop\n\t"
        "sort_done:\n\t"
        :
        : [arr] "r" (wx), [cnt] "r" (n)
        : "eax", "ebx", "ecx", "edx", "cc", "memory"
    );

    printf("排序后数组 wx: ");
    for (int i = 0; i < n; i++) {
        printf("%d%s", wx[i], (i == n - 1) ? "\n" : ", ");
    }
    return 0;
}
