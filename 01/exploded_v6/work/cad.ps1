param([string[]]$names)
$ErrorActionPreference='Stop'
$root=$PWD.Path
$cad="D:\AutoCAD2025\AutoCAD 2025\accoreconsole.exe"
foreach($n in $names){
 $source="$root\output\DXF\$n.dxf"
 $dest="$root\output\DWG\$n.dwg"
 $script="$root\work\$n.scr"
 $log="$root\work\$n.log"
 @('_.ZOOM','_E','(princ (strcat "COUNT=" (itoa (sslength (ssget "_X")))))','_.SAVEAS','_2018',$dest,'_.QUIT','_N','') | Set-Content $script -Encoding ascii
 $proc=Start-Process -FilePath $cad -ArgumentList "/i `"$source`" /s `"$script`" /l en-US" -WindowStyle Hidden -PassThru -RedirectStandardOutput $log
 if(!$proc.WaitForExit(40000)){throw "timeout"}
 $raw=[System.Text.Encoding]::Unicode.GetString([System.IO.File]::ReadAllBytes($log))
 $m=[regex]::Match($raw,"COUNT=([0-9]+)")
 "$n $($proc.ExitCode) $($m.Value) $(Test-Path $dest)"
 if(!(Test-Path $dest)){$raw.Substring([Math]::Max(0,$raw.Length-740))}
}
