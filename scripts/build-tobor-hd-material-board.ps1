param(
  [string]$GeneratedBoard = "artwork\tobor-hd-material-sunlit.png",
  [string]$SurfaceBoard = "public\assets\terrain-textures.png",
  [string]$Output = "artwork\tobor-hd-material-gameplay.png"
)

$ErrorActionPreference = 'Stop'

$generatedPath = (Resolve-Path -LiteralPath $GeneratedBoard).Path
$surfacePath = (Resolve-Path -LiteralPath $SurfaceBoard).Path
$outputPath = [IO.Path]::GetFullPath((Join-Path (Get-Location) $Output))

Add-Type -AssemblyName System.Drawing

$generated = [Drawing.Bitmap]::FromFile($generatedPath)
$surface = [Drawing.Bitmap]::FromFile($surfacePath)
$target = New-Object Drawing.Bitmap 1254, 1254, ([Drawing.Imaging.PixelFormat]::Format32bppArgb)
$graphics = [Drawing.Graphics]::FromImage($target)
$graphics.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
$graphics.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::HighQuality
$graphics.CompositingQuality = [Drawing.Drawing2D.CompositingQuality]::HighQuality

$panelWidth = 418
$panelHeight = 627
$surfaceHalf = [Math]::Floor($surface.Width / 2)

# Bright gameplay surfaces: sand, foliage, water.
$surfacePanels = @(
  [Drawing.Rectangle]::new(0, 0, $surfaceHalf, $surfaceHalf),
  [Drawing.Rectangle]::new($surfaceHalf, $surfaceHalf, $surfaceHalf, $surfaceHalf),
  [Drawing.Rectangle]::new(0, $surfaceHalf, $surfaceHalf, $surfaceHalf)
)
for ($index = 0; $index -lt 3; $index++) {
  $destination = [Drawing.Rectangle]::new($index * $panelWidth, 0, $panelWidth, $panelHeight)
  $graphics.DrawImage($surface, $destination, $surfacePanels[$index], [Drawing.GraphicsUnit]::Pixel)
}

# Keep the generated warm ruins, neutral cave rock and wood/brass panels.
for ($index = 0; $index -lt 3; $index++) {
  $source = [Drawing.Rectangle]::new($index * $panelWidth, $panelHeight, $panelWidth, $panelHeight)
  $destination = [Drawing.Rectangle]::new($index * $panelWidth, $panelHeight, $panelWidth, $panelHeight)
  $graphics.DrawImage($generated, $destination, $source, [Drawing.GraphicsUnit]::Pixel)
}

$graphics.Dispose()
$generated.Dispose()
$surface.Dispose()
$target.Save($outputPath, [Drawing.Imaging.ImageFormat]::Png)
$target.Dispose()

$image = [Drawing.Image]::FromFile($outputPath)
Write-Output ("{0}: {1}x{2}, {3} bytes" -f $outputPath, $image.Width, $image.Height, (Get-Item -LiteralPath $outputPath).Length)
$image.Dispose()
