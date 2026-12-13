# Starts the kit benchmark as a process of its own: it does not belong to the program that started it and keeps
# running when that program closes. Stop it by creating an empty file named STOP in the run folder.
#
#   powershell -ExecutionPolicy Bypass -File kitbench\start_bench.ps1 -Kit <checkout of pcb-agent-kit>
#              [-Hours 10] [-Workers 4] [-RunDir <folder>] [-Cases T01,T22] [-MaxSeeds 7] [-CopyReport <file>]
param(
    [string]$Kit = "",
    [double]$Hours = 10,
    [int]$Workers = 4,
    [string]$RunDir = (Join-Path $PSScriptRoot "run"),
    [string]$Cases = "",
    [int]$MaxSeeds = -1,
    [string]$CopyReport = ""
)

$python = (Get-Command python.exe -ErrorAction Stop).Source
$bench = Join-Path $PSScriptRoot "bench.py"
$command = "`"$python`" -I -B -X utf8 `"$bench`" watch --hours $Hours --workers $Workers --run-dir `"$RunDir`""
if ($Kit) { $command += " --kit `"$Kit`"" }
if ($Cases) { $command += " --cases $Cases" }
if ($MaxSeeds -ge 0) { $command += " --max-seeds $MaxSeeds" }
if ($CopyReport) { $command += " --copy-report `"$CopyReport`"" }

$hidden = New-CimInstance -ClassName Win32_ProcessStartup -ClientOnly -Property @{ ShowWindow = [uint16]0 }
$started = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{
    CommandLine               = $command
    CurrentDirectory          = $PSScriptRoot
    ProcessStartupInformation = $hidden
}
if ($started.ReturnValue -ne 0) {
    throw "Win32_Process.Create returned $($started.ReturnValue)"
}
"started, watch pid $($started.ProcessId)"
"command: $command"
