/*
 * 实验二 内容1：C 语言控制结构（if / switch / for）调试与反汇编分析
 * 姓名：廖川缘  学号：20241120161
 * 说明：修正实验指导书源码中的两处笔误（scanf_v -> scanf_s，i=d% -> i=%d），
 *       编译时按要求关闭优化（/Od）。
 */
#include <stdio.h>
#include <windows.h>

int main(void) {
    /* 1. if 结构 */
    int wx1 = 1, wx2 = 2;
    if (wx1 == wx2)
        printf("wx1 equal wx2.\n");
    else
        printf("wx1 unequal wx2.\n");

    /* 2. switch 结构 */
    int i = 0;
    printf("请输入整数 i (测试 switch): ");
    scanf_s("%d", &i);
    switch (i) {
    case 1:
        printf("i=%d\n", i);
        break;
    case 2:
        printf("i=%d\n", i);
        break;
    case 4:
    case 5:
        printf("i=%d\n", i);
        break;
    case 8:
        printf("i=%d\n", i);
        break;
    default:
        break;
    }

    /* 3. for 结构 */
    for (i = 0; i < 100; i++) {
        printf("i=%d\n", i);
    }
    return 0;
}
