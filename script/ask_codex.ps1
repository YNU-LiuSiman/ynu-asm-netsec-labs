<#
.SYNOPSIS
    ask_codex.ps1 —— Windows 版 Codex CLI 派活脚本（参考 ask-sol 设计）

时间   : 2026-12-05
原因   : 宿主机为 Windows，PATH 中旧版 codex 0.130 会因模型缓存含 max 字段报错，
         且命令行默认未继承系统代理 127.0.0.1:7897。本脚本封装 Codex 桌面版
         自带新版 codex.exe、系统代理与日志落盘，便于向 Codex 派发编码/审阅/GUI 任务。
结果   : 支持 -Check / -Work / -Gui / -Review / -Resume 五种模式，日志保存在 ~/.ask-codex/。

用法示例:
    .\script\ask_codex.ps1 -Check
    .\script\ask_codex.ps1 -Work -Dir "D:\path\to\dir" -Task "任务描述"
    .\script\ask_codex.ps1 -Gui  -Dir "D:\path\to\dir" -Task "打开 VS 并截图"
    .\script\ask_codex.ps1 -Review -Dir "D:\path\to\repo" -Task "补充要求"
    .\script\ask_codex.ps1 -Resume -SessionId "<id>" -Dir "D:\path\to\dir" -Task "追加任务"
#>
param(
    [switch]$Check,
    [switch]$Work,
    [switch]$Gui,
    [switch]$Review,
    [switch]$Resume,
    [string]$Dir = (Get-Location).Path,
    [string]$Task = "",
    [string]$SessionId = "",
    [string]$Model = "gpt-6.2-astra",
    [string]$Effort = "medium",
    [int]$TimeoutSec = 300
)

$ErrorActionPreference = "Stop"

# 1. 自动定位最新 Codex 桌面版自带 CLI，找不到再回退 PATH
$CodexExe = $null
$winApps = Get-ChildItem "C:\Program Files\WindowsApps\OpenAI.Codex_*\app\resources\codex.exe" -ErrorAction SilentlyContinue |
    Sort-Object FullName -Descending | Select-Object -First 1
if ($winApps) {
    $CodexExe = $winApps.FullName
} else {
    $cmd = Get-Command codex -ErrorAction SilentlyContinue
    if ($cmd) { $CodexExe = $cmd.Source }
}
if (-not $CodexExe -or -not (Test-Path $CodexExe)) {
    Write-Error "未找到 codex.exe，请确认已安装 Codex / ChatGPT 桌面版。"
    exit 1
}

# 2. 继承 Windows 系统代理（若环境变量未设置）
if (-not $env:HTTPS_PROXY -and -not $env:HTTP_PROXY) {
    $ie = Get-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings' -ErrorAction SilentlyContinue
    if ($ie -and $ie.ProxyEnable -eq 1 -and $ie.ProxyServer) {
        $proxyUrl = if ($ie.ProxyServer -match "^https?://") { $ie.ProxyServer } else { "http://$($ie.ProxyServer)" }
        $env:HTTP_PROXY = $proxyUrl
        $env:HTTPS_PROXY = $proxyUrl
    }
}

# 3. 日志目录
$LogDir = Join-Path $env:USERPROFILE ".ask-codex"
New-Item -ItemType Directory -Force -Path $LogDir | Out-Null
$Stamp = Get-Date -Format "yyyyMMdd-HHmmss"

$Rules = "规则：只做任务写明的，不顺手加无关功能；任务里的事实和代码/数据对不上时先停下来指出；不擅自 git commit 或 push。最后用中文交回：做了哪些操作、产出了哪些文件路径及结果。"

function Invoke-CodexExec {
    param(
        [string]$Name,
        [string[]]$CodexArgs,
        [string]$PromptText
    )
    $outFile = Join-Path $LogDir "$Stamp-$Name.md"
    $errFile = Join-Path $LogDir "$Stamp-$Name.log"
    $stdoutFile = Join-Path $LogDir "$Stamp-$Name.stdout.log"
    $promptFile = Join-Path $LogDir "$Stamp-$Name.prompt.txt"
    [System.IO.File]::WriteAllText($promptFile, $PromptText, [System.Text.UTF8Encoding]::new($false))

    $fullArgs = @("exec") + $CodexArgs + @("-o", $outFile, "-")
    $p = Start-Process -FilePath $CodexExe `
        -ArgumentList $fullArgs `
        -RedirectStandardInput $promptFile `
        -RedirectStandardOutput $stdoutFile `
        -RedirectStandardError $errFile `
        -NoNewWindow -PassThru

    $finished = $p.WaitForExit($TimeoutSec * 1000)
    if (-not $finished) {
        try { $p.Kill() } catch {}
        Write-Host "Codex 执行超时（>${TimeoutSec}s），日志: $errFile"
        if (Test-Path $errFile) { Get-Content $errFile -Tail 20 }
        exit 124
    }

    $rc = $p.ExitCode
    $sid = ""
    if (Test-Path $errFile) {
        $m = Select-String -Path $errFile -Pattern "^session id:\s*(\S+)" | Select-Object -First 1
        if ($m) { $sid = $m.Matches[0].Groups[1].Value }
    }

    if ($rc -ne 0) {
        Write-Host "Codex 运行失败 (rc=$rc)，日志: $errFile"
        if (Test-Path $errFile) { Get-Content $errFile -Tail 25 }
        exit $rc
    }

    Write-Host "会话ID: $sid"
    Write-Host "过程日志: $errFile"
    Write-Host "----- Codex 汇报 -----"
    if (Test-Path $outFile) {
        Get-Content $outFile -Encoding UTF8
    }
}

if ($Check) {
    $loginOut = & $CodexExe login status 2>&1
    if ($LASTEXITCODE -ne 0) {
        Write-Error "Codex 未登录，请先在桌面版登录：$loginOut"
        exit 1
    }
    $tmpDir = Join-Path $env:TEMP "ask_codex_check"
    New-Item -ItemType Directory -Force -Path $tmpDir | Out-Null
    Invoke-CodexExec -Name "check" `
        -CodexArgs @("-m", $Model, "-c", 'model_reasoning_effort="low"', "-s", "read-only", "--skip-git-repo-check", "-C", $tmpDir) `
        -PromptText "只回复这一句：GPT 已接通"
    exit 0
}

if ($Resume) {
    if (-not $SessionId -or -not $Task) {
        Write-Error "用法: -Resume -SessionId <id> -Dir <目录> -Task <追加任务>"
        exit 2
    }
    Invoke-CodexExec -Name "resume" `
        -CodexArgs @("resume", $SessionId, "-m", $Model, "-c", "model_reasoning_effort=`"$Effort`"", "-c", 'sandbox_mode="workspace-write"') `
        -PromptText "$Task`n`n$Rules"
    exit 0
}

if ($Review) {
    $reviewAsk = "你是终审，只看不改。先检查工作区改动，对照要求逐条审查并中文输出结论与问题。$Task"
    Invoke-CodexExec -Name "review" `
        -CodexArgs @("-m", $Model, "-c", "model_reasoning_effort=`"$Effort`"", "-s", "read-only", "-C", $Dir) `
        -PromptText $reviewAsk
    exit 0
}

if ($Gui) {
    if (-not $Task) {
        Write-Error "用法: -Gui -Dir <目录> -Task <GUI操作与截图任务>"
        exit 2
    }
    Invoke-CodexExec -Name "gui" `
        -CodexArgs @("-m", $Model, "-c", "model_reasoning_effort=`"$Effort`"", "-s", "danger-full-access", "--skip-git-repo-check", "-C", $Dir) `
        -PromptText "$Task`n`n$Rules"
    exit 0
}

if ($Work -or $Task) {
    if (-not $Task) {
        Write-Error "用法: -Work -Dir <目录> -Task <任务描述>"
        exit 2
    }
    Invoke-CodexExec -Name "work" `
        -CodexArgs @("-m", $Model, "-c", "model_reasoning_effort=`"$Effort`"", "-s", "workspace-write", "--skip-git-repo-check", "-C", $Dir) `
        -PromptText "$Task`n`n$Rules"
    exit 0
}

Write-Host "用法: .\script\ask_codex.ps1 -Check | -Work | -Gui | -Review | -Resume"
exit 2
