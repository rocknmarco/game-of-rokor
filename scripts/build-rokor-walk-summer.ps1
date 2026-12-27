param(
  [string]$Source = "artwork\rokor-summer-alpha-v4.png",
  [string]$Output = "public\assets\rokor-walk-summer-v4.png"
)

$ErrorActionPreference = 'Stop'

$sourcePath = (Resolve-Path -LiteralPath $Source).Path
$outputPath = [IO.Path]::GetFullPath((Join-Path (Get-Location) $Output))

Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies 'System.Drawing' -TypeDefinition @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;

public static class RokorSummerWalkBuilder
{
    private static Rectangle FigureBounds(Bitmap image, Rectangle cell)
    {
        int minX = cell.Right;
        int minY = cell.Bottom;
        int maxX = -1;
        int maxY = -1;
        for (int y = cell.Top; y < cell.Bottom; y++)
        {
            for (int x = cell.Left; x < cell.Right; x++)
            {
                if (image.GetPixel(x, y).A <= 8) continue;
                minX = Math.Min(minX, x);
                minY = Math.Min(minY, y);
                maxX = Math.Max(maxX, x);
                maxY = Math.Max(maxY, y);
            }
        }
        if (maxX < 0) throw new InvalidOperationException("In einer Laufphase wurde keine Figur gefunden.");
        return Rectangle.FromLTRB(minX, minY, maxX + 1, maxY + 1);
    }

    public static void Build(string sourcePath, string outputPath)
    {
        const int frameSize = 64;
        const int baseline = 58;
        const int centerX = 32;
        const int maximumWidth = 31;
        const int maximumHeight = 45;

        using (var source = new Bitmap(sourcePath))
        using (var target = new Bitmap(256, 128, PixelFormat.Format32bppArgb))
        using (var graphics = Graphics.FromImage(target))
        {
            graphics.Clear(Color.Transparent);
            graphics.CompositingMode = CompositingMode.SourceCopy;
            graphics.InterpolationMode = InterpolationMode.HighQualityBicubic;
            graphics.PixelOffsetMode = PixelOffsetMode.HighQuality;

            for (int row = 0; row < 2; row++)
            {
                for (int column = 0; column < 4; column++)
                {
                    int x0 = (int)Math.Floor(column * source.Width / 4.0);
                    int x1 = (int)Math.Floor((column + 1) * source.Width / 4.0);
                    int y0 = (int)Math.Floor(row * source.Height / 2.0);
                    int y1 = (int)Math.Floor((row + 1) * source.Height / 2.0);
                    Rectangle bounds = FigureBounds(source, Rectangle.FromLTRB(x0, y0, x1, y1));
                    double scale = Math.Min(maximumWidth / (double)bounds.Width, maximumHeight / (double)bounds.Height);
                    int width = Math.Max(1, (int)Math.Round(bounds.Width * scale));
                    int height = Math.Max(1, (int)Math.Round(bounds.Height * scale));
                    int destinationX = column * frameSize + centerX - width / 2;
                    int destinationY = row * frameSize + baseline - height + 1;

                    graphics.DrawImage(
                        source,
                        new Rectangle(destinationX, destinationY, width, height),
                        bounds,
                        GraphicsUnit.Pixel
                    );
                }
            }
            target.Save(outputPath, ImageFormat.Png);
        }
    }
}
'@

[RokorSummerWalkBuilder]::Build($sourcePath, $outputPath)
$image = [Drawing.Image]::FromFile($outputPath)
Write-Output ("{0}: {1}x{2}, {3} bytes" -f $outputPath, $image.Width, $image.Height, (Get-Item -LiteralPath $outputPath).Length)
$image.Dispose()
