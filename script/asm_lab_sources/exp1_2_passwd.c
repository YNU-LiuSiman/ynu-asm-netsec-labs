/*
 * 实验一 内容2：Windows MSVC x86 内联汇编密码生成器
 * 功能：输入姓名拼音与学号，通过内联汇编进行多轮循环移位、异或混洗与四类字符集映射，
 *       生成 16 位高复杂度密码（强制包含大写、小写、数字、特殊符号四类字符）。
 * 姓名：廖川缘  学号：20241120161
 * 平台：Visual Studio (Win32 / x86, /Od 禁止优化)
 */
#include <stdio.h>
#include <string.h>

int main(void) {
    char name[64] = "liaochuanyuan";
    char stuid[64] = "20241120161";
    char passwd[17] = {0};

    /* 四类字符表（大写、小写、数字、特殊符号） */
    const char upper_tbl[] = "ABCDEFGHJKLMNPQRSTUVWXYZ";   /* 24 */
    const char lower_tbl[] = "abcdefghijkmnopqrstuvwxyz";  /* 25 */
    const char digit_tbl[] = "2345678901";                 /* 10 */
    const char sym_tbl[]   = "!@#$%^&*?-_=+";              /* 13 */

    int name_len, id_len;
    printf("请输入姓名拼音（默认 liaochuanyuan）: ");
    if (scanf_s("%63s", name, (unsigned)sizeof(name)) != 1) {
        strcpy_s(name, sizeof(name), "liaochuanyuan");
    }
    printf("请输入学号（默认 20241120161）: ");
    if (scanf_s("%63s", stuid, (unsigned)sizeof(stuid)) != 1) {
        strcpy_s(stuid, sizeof(stuid), "20241120161");
    }

    name_len = (int)strlen(name);
    id_len = (int)strlen(stuid);

    /* 核心密码生成逻辑全部使用 x86 内联汇编实现 */
    __asm {
        ; 阶段 1：用姓名拼音和学号混合计算 32 位初始种子 eax
        mov eax, 0x9E3779B9      ; 黄金分割常量初值
        lea esi, name
        mov ecx, name_len
    hash_name:
        test ecx, ecx
        jz hash_name_done
        movzx edx, byte ptr [esi]
        rol eax, 5               ; 循环左移 5 位扩散熵
        xor eax, edx
        add eax, 0x13579BDF
        inc esi
        dec ecx
        jmp hash_name
    hash_name_done:

        lea esi, stuid
        mov ecx, id_len
    hash_id:
        test ecx, ecx
        jz hash_id_done
        movzx edx, byte ptr [esi]
        ror eax, 7               ; 循环右移 7 位继续混洗
        xor eax, edx
        imul eax, eax, 1664525   ; 线性同余乘数扰动
        add eax, 1013904223
        inc esi
        dec ecx
        jmp hash_id
    hash_id_done:

        ; 阶段 2：迭代生成 16 位密码，按位置轮换四类字符集确保高复杂度
        lea edi, passwd
        xor ecx, ecx             ; i = 0..15
    gen_loop:
        cmp ecx, 16
        jge gen_done

        ; 每位更新内部状态：eax = rol(eax, 3) ^ (eax >> 11) + 0x27D4EB2D
        mov ebx, eax
        rol eax, 3
        shr ebx, 11
        xor eax, ebx
        add eax, 0x27D4EB2D

        mov ebx, ecx
        and ebx, 3               ; i % 4 决定字符类别（0:大写 1:小写 2:数字 3:符号）

        cmp ebx, 0
        je pick_upper
        cmp ebx, 1
        je pick_lower
        cmp ebx, 2
        je pick_digit

        ; 默认分支：特殊符号
        push eax
        xor edx, edx
        mov esi, 13
        div esi                  ; edx = eax % 13
        lea esi, sym_tbl
        mov dl, [esi + edx]
        pop eax
        jmp store_ch

    pick_upper:
        push eax
        xor edx, edx
        mov esi, 24
        div esi                  ; edx = eax % 24
        lea esi, upper_tbl
        mov dl, [esi + edx]
        pop eax
        jmp store_ch

    pick_lower:
        push eax
        xor edx, edx
        mov esi, 25
        div esi                  ; edx = eax % 25
        lea esi, lower_tbl
        mov dl, [esi + edx]
        pop eax
        jmp store_ch

    pick_digit:
        push eax
        xor edx, edx
        mov esi, 10
        div esi                  ; edx = eax % 10
        lea esi, digit_tbl
        mov dl, [esi + edx]
        pop eax

    store_ch:
        mov [edi + ecx], dl      ; passwd[i] = 选出的字符
        inc ecx
        jmp gen_loop

    gen_done:
        mov byte ptr [edi + 16], 0 ; 字符串结束符 '\0'
    }

    printf("\n姓名拼音：%s\n", name);
    printf("学    号：%s\n", stuid);
    printf("生成的 16 位高复杂度密码：%s\n", passwd);
    return 0;
}
