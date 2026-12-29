param([string[]]$names)
$ErrorActionPreference='Stop'
$root=$PWD.Path
$cad="D:\AutoCAD2025\AutoCAD 2025\accoreconsole.exe"
foreach($n in $names){
 $source="$root\output\DWG\$n.dwg"
 $dest="$root\output\DWG\$n.dwg"
 $script="$root\work\check$n.scr"
 $log="$root\work\check$n.log"
 @('_.ZOOM','_E','(princ (strcat "COUNT=" (itoa (sslength (ssget "_X")))))','_.QUIT','_N','') | Set-Content $script -Encoding ascii
 $proc=Start-Process -FilePath $cad -ArgumentList "/i `"$source`" /s `"$script`" /l en-US" -WindowStyle Hidden -PassThru -RedirectStandardOutput $log
 if(!$proc.WaitForExit(40000)){throw "timeout"}
 $raw=[System.Text.Encoding]::Unicode.GetString([System.IO.File]::ReadAllBytes($log))
 $m=[regex]::Match($raw,"COUNT=([0-9]+)")
 "$n $($proc.ExitCode) $($m.Value) $(Test-Path $dest)"
 if([int]$m.Groups[1].Value -ne [int](Get-Content "work\$n.count")){$raw.Substring([Math]::Max(0,$raw.Length-740))}
}
