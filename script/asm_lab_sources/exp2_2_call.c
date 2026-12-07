/*
 * 实验二 内容2：C 语言函数调用（x86 与 x64）反汇编与栈帧分析
 * 姓名：廖川缘  学号：20241120161
 * 说明：分别编译为 Win32 (x86) 与 x64（关闭优化 /Od），在反汇编窗口中分析
 *       wx = test(a, b, c) 的参数传递、返回值、栈平衡与返回过程。
 */
#include <stdio.h>
#include <windows.h>

int test(int x, int y, int z) {
    int wx;
    wx = x;
    if (x < y) wx = y;
    if (wx < z) wx = z;
    return wx;
}

int main(void) {
    int a = 2, b = 3, c = 4, wx;
    wx = test(a, b, c);
    printf("wx = test(%d, %d, %d) = %d\n", a, b, c, wx);
    return 0;
}
