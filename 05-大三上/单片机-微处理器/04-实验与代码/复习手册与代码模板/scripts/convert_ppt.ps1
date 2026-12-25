$ErrorActionPreference = "Continue"
$src = "D:\cxiazai\单片机复习\src"
$out = "D:\cxiazai\单片机复习\slides"
$app = New-Object -ComObject PowerPoint.Application
Get-ChildItem -Path $src -Filter *.ppt | ForEach-Object {
    $name = $_.BaseName
    $dir = Join-Path $out $name
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
    try {
        $p = $app.Presentations.Open($_.FullName, $true, $false, $false)
        $pptx = Join-Path $src ($name + ".pptx")
        $p.SaveAs($pptx, 24)
        $i = 1
        foreach ($s in $p.Slides) {
            $f = Join-Path $dir ("s{0:D3}.png" -f $i)
            $s.Export($f, "PNG", 1280, 960)
            $i++
        }
        $p.Close()
        Write-Output "OK $name $($i-1)"
    } catch { Write-Output "FAIL $name $_" }
}
$app.Quit()

$w = New-Object -ComObject Word.Application
$w.Visible = $false
$d = $w.Documents.Open("$src\单片机系统设计第一讲.doc", $false, $true)
$d.SaveAs2("$src\单片机系统设计第一讲.docx", 16)
$d.Close()
$w.Quit()
Write-Output "doc ok"
