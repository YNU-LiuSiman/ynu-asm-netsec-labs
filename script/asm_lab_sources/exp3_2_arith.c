/*
 * 实验三 内容2：gcc AT&T 内联汇编完成四则运算
 * 公式：wx = (wx1 + wx4) * (wx3 - wx2) / 10
 * 姓名：廖川缘  学号：20241120161
 */
#include <stdio.h>

static int calc_asm(int wx1, int wx2, int wx3, int wx4) {
    int wx = 0;
    __asm__ __volatile__ (
        "movl %[v1], %%eax\n\t"     /* eax = wx1 */
        "addl %[v4], %%eax\n\t"     /* eax = wx1 + wx4 */
        "movl %[v3], %%ebx\n\t"     /* ebx = wx3 */
        "subl %[v2], %%ebx\n\t"     /* ebx = wx3 - wx2 */
        "imull %%ebx, %%eax\n\t"    /* eax = (wx1 + wx4) * (wx3 - wx2) */
        "cltd\n\t"                  /* 将 eax 符号扩展至 edx:eax，供带符号除法使用 */
        "movl $10, %%ecx\n\t"       /* ecx = 10 */
        "idivl %%ecx\n\t"           /* eax = (edx:eax) / 10 (商), edx = 余数 */
        "movl %%eax, %[res]\n\t"    /* wx = eax */
        : [res] "=r" (wx)
        : [v1] "m" (wx1), [v2] "m" (wx2), [v3] "m" (wx3), [v4] "m" (wx4)
        : "eax", "ebx", "ecx", "edx", "cc"
    );
    return wx;
}

int main(void) {
    int wx1 = 25, wx2 = 12, wx3 = 52, wx4 = 15;
    int wx = calc_asm(wx1, wx2, wx3, wx4);
    int ref = (wx1 + wx4) * (wx3 - wx2) / 10;

    printf("测试组1: wx1=%d, wx2=%d, wx3=%d, wx4=%d\n", wx1, wx2, wx3, wx4);
    printf("  内联汇编结果 wx = (%d + %d) * (%d - %d) / 10 = %d (C验证: %d)\n",
           wx1, wx4, wx3, wx2, wx, ref);

    int a1 = -10, a2 = 25, a3 = 5, a4 = 30;
    int wx_neg = calc_asm(a1, a2, a3, a4);
    int ref_neg = (a1 + a4) * (a3 - a2) / 10;

    printf("测试组2: wx1=%d, wx2=%d, wx3=%d, wx4=%d\n", a1, a2, a3, a4);
    printf("  内联汇编结果 wx = (%d + %d) * (%d - %d) / 10 = %d (C验证: %d)\n",
           a1, a4, a3, a2, wx_neg, ref_neg);
    return 0;
}
