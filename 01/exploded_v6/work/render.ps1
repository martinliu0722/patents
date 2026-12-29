$ErrorActionPreference='Stop'
$src=(Get-ChildItem output -Filter '*.docx' | Where-Object {$_.Name -notlike '~*'} | Select-Object -First 1).FullName
$pdf=[IO.Path]::ChangeExtension($src,'pdf')
$word=New-Object -ComObject Word.Application
$word.Visible=$false
$word.DisplayAlerts=0
try{
 $doc=$word.Documents.Open($src,$false,$true,$false)
 $doc.Repaginate()
 $doc.ExportAsFixedFormat($pdf,17)
 Write-Output "pages=$($doc.ComputeStatistics(2)) shapes=$($doc.InlineShapes.Count) tables=$($doc.Tables.Count)"
}finally{
 if($doc){$doc.Close(0)}
 $word.Quit()
}
