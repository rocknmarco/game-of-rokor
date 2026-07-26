param(
  [string]$Source = "artwork\rokor-walk-side-step-source-v3.png",
  [string]$Base = "public\assets\rokor-walk-stable-v2.png",
  [string]$Output = "public\assets\rokor-walk-maritime-v3.png"
)

$ErrorActionPreference = 'Stop'

$sourcePath = (Resolve-Path -LiteralPath $Source).Path
$basePath = (Resolve-Path -LiteralPath $Base).Path
$outputPath = [IO.Path]::GetFullPath((Join-Path (Get-Location) $Output))

Add-Type -AssemblyName System.Drawing
Add-Type -ReferencedAssemblies 'System.Drawing' -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;

public static class RokorWalkBuilder
{
    private static bool IsConnectedBackground(Color color)
    {
        int maximum = Math.Max(color.R, Math.Max(color.G, color.B));
        int minimum = Math.Min(color.R, Math.Min(color.G, color.B));
        return maximum - minimum <= 18 && minimum >= 210;
    }

    private static Bitmap ExtractFigure(Bitmap source, Rectangle sourceCell)
    {
        var cell = new Bitmap(sourceCell.Width, sourceCell.Height, PixelFormat.Format32bppArgb);
        using (var graphics = Graphics.FromImage(cell))
        {
            graphics.CompositingMode = CompositingMode.SourceCopy;
            graphics.DrawImage(source, new Rectangle(0, 0, cell.Width, cell.Height), sourceCell, GraphicsUnit.Pixel);
        }

        var background = new bool[cell.Width, cell.Height];
        var queued = new bool[cell.Width, cell.Height];
        var queue = new Queue<Point>();
        Action<int, int> enqueue = (x, y) =>
        {
            if (x < 0 || y < 0 || x >= cell.Width || y >= cell.Height || queued[x, y]) return;
            queued[x, y] = true;
            if (IsConnectedBackground(cell.GetPixel(x, y))) queue.Enqueue(new Point(x, y));
        };

        for (int x = 0; x < cell.Width; x++)
        {
            enqueue(x, 0);
            enqueue(x, cell.Height - 1);
        }
        for (int y = 0; y < cell.Height; y++)
        {
            enqueue(0, y);
            enqueue(cell.Width - 1, y);
        }

        while (queue.Count > 0)
        {
            Point point = queue.Dequeue();
            background[point.X, point.Y] = true;
            enqueue(point.X - 1, point.Y);
            enqueue(point.X + 1, point.Y);
            enqueue(point.X, point.Y - 1);
            enqueue(point.X, point.Y + 1);
        }

        for (int y = 0; y < cell.Height; y++)
        {
            for (int x = 0; x < cell.Width; x++)
            {
                if (background[x, y]) cell.SetPixel(x, y, Color.Transparent);
            }
        }
        return cell;
    }

    private static Rectangle FigureBounds(Bitmap image)
    {
        int minX = image.Width;
        int minY = image.Height;
        int maxX = -1;
        int maxY = -1;
        for (int y = 0; y < image.Height; y++)
        {
            for (int x = 0; x < image.Width; x++)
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

    public static void Build(string sourcePath, string basePath, string outputPath)
    {
        const int frameSize = 64;
        const int baseline = 58;
        const int centerX = 32;
        const int maximumWidth = 31;
        const int maximumHeight = 44;

        using (var source = new Bitmap(sourcePath))
        using (var baseSheet = new Bitmap(basePath))
        using (var target = new Bitmap(256, 128, PixelFormat.Format32bppArgb))
        using (var graphics = Graphics.FromImage(target))
        {
            graphics.CompositingMode = CompositingMode.SourceCopy;
            graphics.DrawImageUnscaled(baseSheet, 0, 0);

            // Front and back retain the already stable Tobor gait. Only the two
            // side columns are replaced with an unmistakable alternating step.
            for (int row = 0; row < 2; row++)
            {
                for (int column = 2; column < 4; column++)
                {
                    int x0 = (int)Math.Floor(column * source.Width / 4.0);
                    int x1 = (int)Math.Floor((column + 1) * source.Width / 4.0);
                    int y0 = (int)Math.Floor(row * source.Height / 2.0);
                    int y1 = (int)Math.Floor((row + 1) * source.Height / 2.0);
                    using (var figure = ExtractFigure(source, Rectangle.FromLTRB(x0, y0, x1, y1)))
                    {
                        Rectangle bounds = FigureBounds(figure);
                        double scale = Math.Min(maximumWidth / (double)bounds.Width, maximumHeight / (double)bounds.Height);
                        int width = Math.Max(1, (int)Math.Round(bounds.Width * scale));
                        int height = Math.Max(1, (int)Math.Round(bounds.Height * scale));
                        int destinationX = column * frameSize + centerX - width / 2;
                        int destinationY = row * frameSize + baseline - height + 1;

                        graphics.CompositingMode = CompositingMode.SourceCopy;
                        using (var clear = new SolidBrush(Color.Transparent))
                            graphics.FillRectangle(clear, column * frameSize, row * frameSize, frameSize, frameSize);
                        graphics.InterpolationMode = InterpolationMode.HighQualityBicubic;
                        graphics.PixelOffsetMode = PixelOffsetMode.HighQuality;
                        graphics.DrawImage(
                            figure,
                            new Rectangle(destinationX, destinationY, width, height),
                            bounds,
                            GraphicsUnit.Pixel
                        );
                    }
                }
            }
            target.Save(outputPath, ImageFormat.Png);
        }
    }
}
'@

[RokorWalkBuilder]::Build($sourcePath, $basePath, $outputPath)
$image = [Drawing.Image]::FromFile($outputPath)
Write-Output ("{0}: {1}x{2}, {3} bytes" -f $outputPath, $image.Width, $image.Height, (Get-Item -LiteralPath $outputPath).Length)
$image.Dispose()
