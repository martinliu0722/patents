Add-Type -AssemblyName System.Drawing
$root=Join-Path $PWD 'output\PNG'
New-Item -ItemType Directory -Force -Path $root | Out-Null
$sf=[System.Drawing.StringFormat]::new()
$sf.Alignment='Center'
$sf.LineAlignment='Center'
$widths=@{PART=0.42;DETAIL=0.28;HATCH=0.17;AXIS=0.19;CUT=0.55;FLOW=0.38;MARK=0.24;TEXT=0.28}
$pos=0
$sheet=[Drawing.Bitmap]::new(1660,3990)
$sg=[Drawing.Graphics]::FromImage($sheet)
$sg.Clear([Drawing.Color]::White)
$sg.InterpolationMode='HighQualityBicubic'
$sg.TextRenderingHint='AntiAliasGridFit'
$font=[Drawing.Font]::new('Microsoft YaHei',24,[Drawing.GraphicsUnit]::Pixel)
foreach($source in Get-ChildItem output\DXF -Filter *.dxf | Sort-Object {if($_.BaseName -eq "Fig00"){"L"}else{$_.BaseName}}){
 $name=$source.BaseName
 $raw=[IO.File]::ReadAllText($source.FullName,[Text.Encoding]::GetEncoding(936)).Replace("`r","")
 $ext=$raw.Split([string[]]@('$EXTMAX'+"`n"),[System.StringSplitOptions]::None)[1].Split("`n")
 $w=[double]$ext[1];$h=[double]$ext[3]
 $scale=if($name -eq 'Overview'){9}else{16}
 $bitmap=[Drawing.Bitmap]::new([int]($w*$scale),[int]($h*$scale))
 $bitmap.SetResolution($scale*25.4,$scale*25.4)
 $g=[Drawing.Graphics]::FromImage($bitmap)
 $g.Clear([Drawing.Color]::White)
 $g.SmoothingMode='AntiAlias';$g.TextRenderingHint='AntiAliasGridFit'
 $pens=@{}
 foreach($k in $widths.Keys){$pens[$k]=[Drawing.Pen]::new([Drawing.Color]::Black,[single]($widths[$k]*$scale));$pens[$k].StartCap='Round';$pens[$k].EndCap='Round'}
 $rows=($raw -split "ENTITIES`n")[1].Split("`n")
 $idx=0;$count=0
 while($rows[$idx+1] -ne 'ENDSEC'){
  $type=$rows[$idx+1];$idx+=2
  $e=@{}
  while($rows[$idx] -ne '0'){$e[$rows[$idx]]=$rows[$idx+1];$idx+=2}
  $pen=$pens[$e['8']]
  $x=[single]([double]$e['10']*$scale);$y=[single](($h-[double]$e['20'])*$scale)
  switch ($type){
   'LINE' {$g.DrawLine($pen,$x,$y,[single]([double]$e['11']*$scale),[single](($h-[double]$e['21'])*$scale))}
   'CIRCLE' {$r=[double]$e['40']*$scale;$g.DrawEllipse($pen,[single]($x-$r),[single]($y-$r),[single](2*$r),[single](2*$r))}
   'TEXT' {
    $family=if($e['7'] -eq 'CN'){'SimHei'}else{'Arial'}
    $size=[double]$e['40']*$scale/0.71
    $f=[Drawing.Font]::new($family,[single]$size,[Drawing.GraphicsUnit]::Pixel)
    $g.DrawString($e['1'],$f,[Drawing.Brushes]::Black,[Drawing.PointF]::new($x,$y),$sf)
    $f.Dispose()
   }
   default {throw "unsupported $type"}
  }
  $count++
 }
 if($count -ne [int](Get-Content "work\$name.count")){throw "$name count mismatch"}
 $g.Dispose()
 foreach($p in $pens.Values){$p.Dispose()}
 $bitmap.Save((Join-Path $root "$name.png"),[Drawing.Imaging.ImageFormat]::Png)
 "$name $($bitmap.Width) x $($bitmap.Height) $count"
 if ($name -ne 'Overview'){
  $xx=($pos%2)*830
  $yy=[math]::Floor($pos/2)*570
  $hh=[int](726*$h/$w)
  $sg.DrawImage($bitmap,[Drawing.Rectangle]::new(($xx+52),($yy+285-$hh/2),726,$hh))
  $pos++
 }
 $bitmap.Dispose()
}
$sg.Dispose()
$sheet.Save((Join-Path $root 'Preview.png'),[Drawing.Imaging.ImageFormat]::Png)
$sheet.Dispose()
$font.Dispose();$sf.Dispose()
Compress-Archive -Path "$root\*.png" -DestinationPath 'output\专利附图_PNG.zip' -Force
