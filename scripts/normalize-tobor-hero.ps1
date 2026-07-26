param(
  [string]$Source = "public\assets\rokor-walk.png",
  [string]$Output = "public\assets\rokor-walk-stable-v2.png"
)

$ErrorActionPreference = 'Stop'

$sourcePath = (Resolve-Path -LiteralPath $Source).Path
$outputPath = [IO.Path]::GetFullPath((Join-Path (Get-Location) $Output))

Add-Type -AssemblyName System.Drawing

$frameSize = 64
$baseline = 58
$centerX = 32
$sourceImage = [Drawing.Bitmap]::FromFile($sourcePath)
$target = New-Object Drawing.Bitmap $sourceImage.Width, $sourceImage.Height, ([Drawing.Imaging.PixelFormat]::Format32bppArgb)
$graphics = [Drawing.Graphics]::FromImage($target)
$graphics.Clear([Drawing.Color]::Transparent)
$graphics.CompositingMode = [Drawing.Drawing2D.CompositingMode]::SourceCopy
$graphics.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
$graphics.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::Half

for ($row = 0; $row -lt 2; $row++) {
  for ($column = 0; $column -lt 4; $column++) {
    $minX = $frameSize
    $minY = $frameSize
    $maxX = -1
    $maxY = -1
    for ($y = 0; $y -lt $frameSize; $y++) {
      for ($x = 0; $x -lt $frameSize; $x++) {
        if ($sourceImage.GetPixel($column * $frameSize + $x, $row * $frameSize + $y).A -le 8) { continue }
        $minX = [Math]::Min($minX, $x)
        $minY = [Math]::Min($minY, $y)
        $maxX = [Math]::Max($maxX, $x)
        $maxY = [Math]::Max($maxY, $y)
      }
    }
    if ($maxX -lt 0) { continue }

    $visualCenter = ($minX + $maxX) / 2
    $offsetX = [Math]::Round($centerX - $visualCenter)
    $offsetY = $baseline - $maxY
    $sourceRect = [Drawing.Rectangle]::new($column * $frameSize, $row * $frameSize, $frameSize, $frameSize)
    $destinationRect = [Drawing.Rectangle]::new(
      $column * $frameSize + $offsetX,
      $row * $frameSize + $offsetY,
      $frameSize,
      $frameSize
    )
    $graphics.DrawImage($sourceImage, $destinationRect, $sourceRect, [Drawing.GraphicsUnit]::Pixel)
  }
}

$graphics.Dispose()
$sourceImage.Dispose()
$target.Save($outputPath, [Drawing.Imaging.ImageFormat]::Png)
$target.Dispose()

$image = [Drawing.Image]::FromFile($outputPath)
Write-Output ("{0}: {1}x{2}, {3} bytes" -f $outputPath, $image.Width, $image.Height, (Get-Item -LiteralPath $outputPath).Length)
$image.Dispose()
