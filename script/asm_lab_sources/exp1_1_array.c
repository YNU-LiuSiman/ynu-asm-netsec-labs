/*
 * 实验一 内容1：Windows MSVC x86 内联汇编统计带符号整数数组
 * 功能：求数组 wx[10] 的最大值、最小值、正数个数、负数个数
 * 姓名：廖川缘  学号：20241120161
 * 平台：Visual Studio (Win32 / x86, /Od 禁止优化)
 */
#include <stdio.h>

int main(void) {
    int wx[10] = {25, -14, 0, 89, -37, 12, -5, 64, 3, -21};
    int n = 10;
    int max_val = 0, min_val = 0, pos_cnt = 0, neg_cnt = 0;

    __asm {
        lea esi, wx              ; esi = &wx[0]
        mov ecx, n               ; ecx = 数组长度 10
        mov eax, [esi]           ; eax = max_val 初值 wx[0]
        mov ebx, [esi]           ; ebx = min_val 初值 wx[0]
        xor edx, edx             ; edx = pos_cnt = 0
        xor edi, edi             ; edi = neg_cnt = 0

    loop_start:
        push ecx                 ; 保存外层循环计数
        mov ecx, [esi]           ; ecx = 当前元素 wx[i]

        cmp ecx, eax             ; 比较 wx[i] 与当前最大值
        jle check_min
        mov eax, ecx             ; 更新最大值
    check_min:
        cmp ecx, ebx             ; 比较 wx[i] 与当前最小值
        jge check_sign
        mov ebx, ecx             ; 更新最小值
    check_sign:
        cmp ecx, 0               ; 判断正负（0 既非正数也非负数）
        jg is_pos
        jl is_neg
        jmp next_elem
    is_pos:
        inc edx                  ; pos_cnt++
        jmp next_elem
    is_neg:
        inc edi                  ; neg_cnt++
    next_elem:
        add esi, 4               ; 指向下一个 int 元素
        pop ecx                  ; 恢复循环计数
        dec ecx
        jnz loop_start

        mov max_val, eax         ; 写回 C 变量
        mov min_val, ebx
        mov pos_cnt, edx
        mov neg_cnt, edi
    }

    printf("姓名：廖川缘  学号：20241120161\n");
    printf("数组 wx[10] = {");
    for (int i = 0; i < n; i++) {
        printf("%d%s", wx[i], (i == n - 1) ? "}\n" : ", ");
    }
    printf("最大值 max = %d\n", max_val);
    printf("最小值 min = %d\n", min_val);
    printf("正数个数   = %d\n", pos_cnt);
    printf("负数个数   = %d\n", neg_cnt);
    return 0;
}
