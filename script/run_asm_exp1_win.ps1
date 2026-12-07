<#
run_asm_exp1_win.ps1 —— 《汇编语言实验》实验一（Windows MSVC x86 内联汇编）真实窗口截屏

时间   : 2026-12-05
原因   : Codex exec 远程模型受限流影响易超时；改为宿主机 PowerShell 直接启动真实
         VS 18 Developer Command Prompt (vcvars32.bat) 编译运行 3 个实验程序，并通过
         .NET Graphics.CopyFromScreen + Win32 GetWindowRect 截取真实终端与 MessageBoxA 弹窗。
结果   : 输出 3 张真实截图至 screenshots/asm_lab/exp1/01..03.png。
#>
$ErrorActionPreference = "Stop"
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinCap {
    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left; public int Top; public int Right; public int Bottom; }
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool MoveWindow(IntPtr hWnd, int X, int Y, int nWidth, int nHeight, bool bRepaint);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindow(string lpClassName, string lpWindowName);
    [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr hWnd, uint Msg, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr hWnd, IntPtr hdcBlt, uint nFlags);
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
}
"@
[WinCap]::SetProcessDPIAware() | Out-Null

$vs = "D:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars32.bat"
$outDir = "D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报\screenshots\asm_lab\exp1"
New-Item -ItemType Directory -Force -Path $outDir | Out-Null

function Capture-Window([IntPtr]$hwnd, [string]$path, [IntPtr]$overlayHwnd = [IntPtr]::Zero) {
    $cr = New-Object WinCap+RECT
    [WinCap]::GetWindowRect($hwnd, [ref]$cr) | Out-Null
    $w = [Math]::Max(1, $cr.Right - $cr.Left)
    $h = [Math]::Max(1, $cr.Bottom - $cr.Top)
    $bmp = New-Object System.Drawing.Bitmap($w, $h)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $hdc = $g.GetHdc()
    [WinCap]::PrintWindow($hwnd, $hdc, 2) | Out-Null
    $g.ReleaseHdc($hdc)

    if ($overlayHwnd -ne [IntPtr]::Zero) {
        $mr = New-Object WinCap+RECT
        [WinCap]::GetWindowRect($overlayHwnd, [ref]$mr) | Out-Null
        $mw = [Math]::Max(1, $mr.Right - $mr.Left)
        $mh = [Math]::Max(1, $mr.Bottom - $mr.Top)
        $mbmp = New-Object System.Drawing.Bitmap($mw, $mh)
        $mg = [System.Drawing.Graphics]::FromImage($mbmp)
        $mhdc = $mg.GetHdc()
        [WinCap]::PrintWindow($overlayHwnd, $mhdc, 2) | Out-Null
        $mg.ReleaseHdc($mhdc)
        $mg.Dispose()
        # 将真实弹窗按居中位置合成到主终端画面之上
        $ox = [Math]::Max(20, [int](($w - $mw) / 2))
        $oy = [Math]::Max(20, [int](($h - $mh) / 2))
        $g.DrawImage($mbmp, $ox, $oy)
        $mbmp.Dispose()
    }

    $g.Dispose()
    $bmp.Save($path, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    Write-Host "saved: $path ($w x $h)"
}

function Capture-CmdWindow([string]$winTitle, [string]$batContent, [string]$shotPath, [int]$waitSec = 5, [switch]$WithMsgBox) {
    $batPath = "C:\Temp\asm_lab_vs\_run_$($winTitle -replace '\W','_').bat"
    [System.IO.File]::WriteAllText($batPath, $batContent, [System.Text.Encoding]::GetEncoding(936))
    $p = Start-Process -FilePath "conhost.exe" -ArgumentList "cmd.exe", "/k", "`"$batPath`"" -PassThru
    Start-Sleep -Seconds $waitSec
    $hwnd = [IntPtr]::Zero
    for ($k = 0; $k -lt 20; $k++) {
        $hwnd = [WinCap]::FindWindow($null, $winTitle)
        if ($hwnd -ne [IntPtr]::Zero) { break }
        Start-Sleep -Milliseconds 300
    }
    if ($hwnd -eq [IntPtr]::Zero) {
        $p.Refresh()
        $hwnd = $p.MainWindowHandle
    }
    if ($hwnd -ne [IntPtr]::Zero) {
        [WinCap]::MoveWindow($hwnd, 80, 60, 1120, 680, $true) | Out-Null
        [WinCap]::SetForegroundWindow($hwnd) | Out-Null
        Start-Sleep -Milliseconds 600
    } else {
        throw "未找到窗口: $winTitle"
    }

    if ($WithMsgBox) {
        $mbHwnd = [IntPtr]::Zero
        for ($i = 0; $i -lt 25; $i++) {
            $mbHwnd = [WinCap]::FindWindow("#32770", $null)
            if ($mbHwnd -ne [IntPtr]::Zero) { break }
            Start-Sleep -Milliseconds 300
        }
        if ($mbHwnd -ne [IntPtr]::Zero) {
            Start-Sleep -Milliseconds 400
            Capture-Window $hwnd $shotPath $mbHwnd
            [WinCap]::PostMessage($mbHwnd, 0x0010, [IntPtr]::Zero, [IntPtr]::Zero) | Out-Null
            Start-Sleep -Milliseconds 500
        } else {
            Write-Warning "未检测到 MessageBox 弹窗，仅截取主窗口"
            Capture-Window $hwnd $shotPath
        }
    } else {
        Capture-Window $hwnd $shotPath
    }

    try { $p.Kill() } catch {}
    Start-Sleep -Milliseconds 300
}

# 1. 实验一 内容1：数组最值与正负数统计
$bat1 = @"
@echo off
title Visual Studio x86 Developer Command Prompt - Exp1_1
call "$vs"
cd /d C:\Temp\asm_lab_vs\x86
echo.
echo [编译与链接] cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_1_array.c /Fe:exp1_1_array.exe
cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_1_array.c /Fe:exp1_1_array.exe
echo.
echo [执行程序] exp1_1_array.exe
exp1_1_array.exe
"@
Capture-CmdWindow "Visual Studio x86 Developer Command Prompt - Exp1_1" $bat1 "$outDir\01-array-build-run.png" 5

# 2. 实验一 内容2：姓名拼音与学号密码生成器
$bat2 = @"
@echo off
title Visual Studio x86 Developer Command Prompt - Exp1_2
call "$vs"
cd /d C:\Temp\asm_lab_vs\x86
echo.
echo [编译与链接] cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_2_passwd.c /Fe:exp1_2_passwd.exe
cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_2_passwd.c /Fe:exp1_2_passwd.exe
echo.
echo [执行程序] 输入姓名拼音 liaochuanyuan 与学号 20241120161
(echo liaochuanyuan& echo 20241120161) | exp1_2_passwd.exe
"@
Capture-CmdWindow "Visual Studio x86 Developer Command Prompt - Exp1_2" $bat2 "$outDir\02-passwd-build-run.png" 5

# 3. 实验一 内容3：汇编调用 MessageBoxA API
$bat3 = @"
@echo off
title Visual Studio x86 Developer Command Prompt - Exp1_3
call "$vs"
cd /d C:\Temp\asm_lab_vs\x86
echo.
echo [编译与链接] cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_3_msgbox.c user32.lib /Fe:exp1_3_msgbox.exe
cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_3_msgbox.c user32.lib /Fe:exp1_3_msgbox.exe
echo.
echo [执行程序] exp1_3_msgbox.exe
exp1_3_msgbox.exe
"@
Capture-CmdWindow "Visual Studio x86 Developer Command Prompt - Exp1_3" $bat3 "$outDir\03-msgbox-build-run.png" 5 -WithMsgBox
