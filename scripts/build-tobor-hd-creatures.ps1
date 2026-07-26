param(
  [string]$Source = "artwork\tobor-hd-creatures-alpha.png",
  [string]$Output = "public\games\insel-der-ruinen\creatures-hd.png"
)

$ErrorActionPreference = 'Stop'

$sourcePath = (Resolve-Path -LiteralPath $Source).Path
$outputPath = [IO.Path]::GetFullPath((Join-Path (Get-Location) $Output))

Add-Type -AssemblyName System.Drawing

$sourceImage = [Drawing.Bitmap]::FromFile($sourcePath)
$targetImage = New-Object Drawing.Bitmap 512, 128, ([Drawing.Imaging.PixelFormat]::Format32bppArgb)
$graphics = [Drawing.Graphics]::FromImage($targetImage)
$graphics.Clear([Drawing.Color]::Transparent)
$graphics.CompositingMode = [Drawing.Drawing2D.CompositingMode]::SourceCopy
$graphics.CompositingQuality = [Drawing.Drawing2D.CompositingQuality]::HighQuality
$graphics.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$graphics.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::HighQuality

$quadrantWidth = [Math]::Floor($sourceImage.Width / 2)
$quadrantHeight = [Math]::Floor($sourceImage.Height / 2)
$padding = 8

for ($index = 0; $index -lt 4; $index++) {
  $quadrantX = ($index % 2) * $quadrantWidth
  $quadrantY = [Math]::Floor($index / 2) * $quadrantHeight
  $minX = $quadrantX + $quadrantWidth
  $minY = $quadrantY + $quadrantHeight
  $maxX = $quadrantX
  $maxY = $quadrantY

  for ($y = $quadrantY; $y -lt $quadrantY + $quadrantHeight; $y++) {
    for ($x = $quadrantX; $x -lt $quadrantX + $quadrantWidth; $x++) {
      if ($sourceImage.GetPixel($x, $y).A -le 16) { continue }
      if ($x -lt $minX) { $minX = $x }
      if ($x -gt $maxX) { $maxX = $x }
      if ($y -lt $minY) { $minY = $y }
      if ($y -gt $maxY) { $maxY = $y }
    }
  }

  if ($maxX -lt $minX -or $maxY -lt $minY) {
    throw "Quadrant $index enthält kein sichtbares Wesen."
  }

  $sourceRect = New-Object Drawing.Rectangle $minX, $minY, ($maxX - $minX + 1), ($maxY - $minY + 1)
  $scale = [Math]::Min((128 - 2 * $padding) / $sourceRect.Width, (128 - 2 * $padding) / $sourceRect.Height)
  $drawWidth = [Math]::Max(1, [Math]::Round($sourceRect.Width * $scale))
  $drawHeight = [Math]::Max(1, [Math]::Round($sourceRect.Height * $scale))
  $drawX = $index * 128 + [Math]::Floor((128 - $drawWidth) / 2)
  $drawY = 128 - $padding - $drawHeight
  $targetRect = New-Object Drawing.Rectangle $drawX, $drawY, $drawWidth, $drawHeight
  $graphics.DrawImage($sourceImage, $targetRect, $sourceRect, [Drawing.GraphicsUnit]::Pixel)
}

$graphics.Dispose()
$sourceImage.Dispose()
$targetImage.Save($outputPath, [Drawing.Imaging.ImageFormat]::Png)
$targetImage.Dispose()

$image = [Drawing.Image]::FromFile($outputPath)
Write-Output ("{0}: {1}x{2}, {3} bytes" -f $outputPath, $image.Width, $image.Height, (Get-Item -LiteralPath $outputPath).Length)
$image.Dispose()
