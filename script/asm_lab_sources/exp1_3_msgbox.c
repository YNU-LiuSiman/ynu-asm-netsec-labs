/*
 * 实验一 内容3：使用 x86 内联汇编直接调用 Windows API 函数 MessageBoxA
 * 姓名：廖川缘  学号：20241120161
 * 平台：Visual Studio (Win32 / x86, 链接 user32.lib)
 */
#include <stdio.h>
#include <windows.h>

typedef int (WINAPI *PFN_MSGBOXA)(HWND, LPCSTR, LPCSTR, UINT);

int main(void) {
    const char *title = "汇编语言实验一 - 廖川缘 (20241120161)";
    const char *text  = "姓名：廖川缘\n学号：20241120161\n使用 x86 汇编指令直接调用 MessageBoxA API 成功！";
    PFN_MSGBOXA pMsgBox = MessageBoxA;
    int mb_res = 0;

    printf("准备通过 x86 内联汇编调用 MessageBoxA ...\n");

    /* 按 Win32 __stdcall 调用约定：参数从右向左压栈，由被调用者清理栈空间 */
    __asm {
        push MB_OK | MB_ICONINFORMATION  ; uType (第 4 个参数)
        push title                       ; lpCaption (第 3 个参数)
        push text                        ; lpText (第 2 个参数)
        push 0                           ; hWnd = NULL (第 1 个参数)
        call dword ptr [pMsgBox]         ; 调用 MessageBoxA
        mov mb_res, eax                  ; 保存返回值（点击“确定”返回 IDOK=1）
    }

    printf("MessageBoxA 已关闭，返回值 mb_res = %d (IDOK=%d)\n", mb_res, IDOK);
    return 0;
}
