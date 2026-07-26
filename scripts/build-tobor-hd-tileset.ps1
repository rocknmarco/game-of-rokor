param(
  [string]$Source = "public\games\insel-der-ruinen\tileset-original.png",
  [string]$MaterialReference = "artwork\tobor-material-board-robot3-v4.png",
  [string]$Output = "public\games\insel-der-ruinen\tileset-robot3-v6.png",
  [string]$GroundOutput = "public\games\insel-der-ruinen\ground-robot3-v6.png",
  [string]$CaveOutput = "public\games\insel-der-ruinen\cave-robot3-v6.png"
)

$ErrorActionPreference = 'Stop'

$sourcePath = (Resolve-Path -LiteralPath $Source).Path
$materialPath = (Resolve-Path -LiteralPath $MaterialReference).Path
$outputPath = [IO.Path]::GetFullPath((Join-Path (Get-Location) $Output))
$groundPath = [IO.Path]::GetFullPath((Join-Path (Get-Location) $GroundOutput))
$cavePath = [IO.Path]::GetFullPath((Join-Path (Get-Location) $CaveOutput))

$sourceCode = @'
using System;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Imaging;
using System.Runtime.InteropServices;

public static class ToborMaterialBuilder {
    private static readonly Color[] SourcePalette = {
        Color.FromArgb(0, 0, 0), Color.FromArgb(255, 255, 0), Color.FromArgb(0, 168, 79),
        Color.FromArgb(172, 172, 172), Color.FromArgb(175, 0, 175), Color.FromArgb(175, 0, 0),
        Color.FromArgb(255, 0, 0), Color.FromArgb(255, 172, 0), Color.FromArgb(0, 255, 82),
        Color.FromArgb(175, 255, 175), Color.FromArgb(0, 168, 175), Color.FromArgb(0, 0, 255),
        Color.FromArgb(79, 80, 255), Color.FromArgb(0, 0, 79), Color.FromArgb(79, 80, 0),
        Color.FromArgb(255, 255, 255)
    };

    // A light Robot-III island palette: close to the original colour roles,
    // but with warm Mediterranean daylight and additional tonal range.
    private static readonly Color[] TargetPalette = {
        Color.FromArgb(42, 50, 47), Color.FromArgb(255, 221, 91), Color.FromArgb(65, 145, 82),
        Color.FromArgb(177, 169, 148), Color.FromArgb(177, 82, 139), Color.FromArgb(137, 58, 43),
        Color.FromArgb(219, 80, 48), Color.FromArgb(239, 164, 55), Color.FromArgb(113, 203, 91),
        Color.FromArgb(211, 229, 154), Color.FromArgb(41, 176, 175), Color.FromArgb(37, 119, 164),
        Color.FromArgb(85, 205, 210), Color.FromArgb(38, 79, 97), Color.FromArgb(116, 128, 69),
        Color.FromArgb(255, 242, 199)
    };

    // Material board panels: sand, foliage, water, ruins, rock/metal, wood/gold.
    private static readonly int[] MaterialPanel = { 4, 5, 1, 4, 3, 3, 3, 5, 1, 1, 2, 2, 2, 2, 1, 0 };

    private static uint Read(byte[] bytes, int stride, int x, int y) {
        int i = y * stride + x * 4;
        return (uint)(bytes[i] | bytes[i + 1] << 8 | bytes[i + 2] << 16 | bytes[i + 3] << 24);
    }

    private static void Write(byte[] bytes, int stride, int x, int y, uint value) {
        int i = y * stride + x * 4;
        bytes[i] = (byte)value;
        bytes[i + 1] = (byte)(value >> 8);
        bytes[i + 2] = (byte)(value >> 16);
        bytes[i + 3] = (byte)(value >> 24);
    }

    private static int ClosestPalette(uint value) {
        int blue = (byte)value;
        int green = (byte)(value >> 8);
        int red = (byte)(value >> 16);
        int best = 0;
        int distance = Int32.MaxValue;
        for (int i = 0; i < SourcePalette.Length; i++) {
            int dr = red - SourcePalette[i].R;
            int dg = green - SourcePalette[i].G;
            int db = blue - SourcePalette[i].B;
            int candidate = dr * dr + dg * dg + db * db;
            if (candidate < distance) {
                distance = candidate;
                best = i;
            }
        }
        return best;
    }

    private static int PositiveMod(long value, int modulo) {
        long result = value % modulo;
        return (int)(result < 0 ? result + modulo : result);
    }

    private static int ForcedMaterialPanel(int tileX, int tileY) {
        // Exact 16x12 source-atlas regions used by the original Tobor object
        // registry. Only terrain/building masks are material-filled; gameplay
        // items keep their individually recoloured drawings.
        if (tileY == 2 && tileX <= 4) return 0;                         // sand
        if (tileY == 6 && tileX <= 8) return 2;                         // water
        if (tileY == 0 && tileX >= 10) return 3;                        // brick walls
        if (tileY == 1 && tileX == 10) return 3;                        // hard wall
        if (tileY == 10 && tileX >= 2 && tileX <= 6) return 0;          // sand walls
        if (tileY == 6 && tileX == 10) return 0;                        // hard sand wall
        if (tileY == 11 && tileX >= 3 && tileX <= 7) return 4;          // dark walls
        if (tileY == 10 && tileX == 14) return 0;                       // path
        if (tileY == 11 && tileX >= 13) return 0;                       // sand decoration
        if ((tileY == 12 || tileY == 13) && tileX >= 13) return 0;      // hard sand
        if (tileY == 14 && tileX <= 3) return 1;                        // island plants
        if (tileY == 14 && tileX >= 14) return 0;                       // hard sand corners
        if (tileY == 21 && tileX <= 6) return 1;                        // dense forest
        if (tileY == 21 && tileX == 7) return 5;                        // woodland path
        if (tileY == 21 && tileX >= 8 && tileX <= 10) return 1;         // grass
        if (tileY == 15 && tileX >= 2) return 4;                        // cave / bedrock path
        if (tileY == 22) return 4;                                     // bedrock / mountain
        if ((tileY == 24 || tileY == 25) && tileX >= 8) return 4;       // mountain edges
        if ((tileY == 11 || tileY == 12) && tileX <= 6) return 3;       // original roofs
        if (tileY >= 27 && tileY <= 29 && tileX >= 13) return 3;        // later roof set
        if (tileY == 13 && tileX == 11) return 5;                       // bridge
        return -1;
    }

    private static uint Recolor(
        uint source,
        int outputX,
        int outputY,
        bool terrain,
        int forcedPanel,
        byte[] material,
        int materialStride,
        int materialWidth,
        int materialHeight
    ) {
        int alpha = (byte)(source >> 24);
        if (alpha == 0) return 0;

        int palette = ClosestPalette(source);
        Color target = TargetPalette[palette];
        int red = target.R;
        int green = target.G;
        int blue = target.B;

        // Never texture the font/UI block; only modernize its palette.
        bool allowTexture = outputY < 840;
        int localX = outputX % 32;
        int localY = outputY % 24;
        int edgeDistance = Math.Min(Math.Min(localX, 31 - localX), Math.Min(localY, 23 - localY));
        double edgeBlend = Math.Min(1.0, Math.Max(0, edgeDistance) / 4.0);

        if (allowTexture && (forcedPanel >= 0 || edgeBlend > 0)) {
            int panel = forcedPanel >= 0 ? forcedPanel : MaterialPanel[palette];
            int panelWidth = materialWidth / 3;
            int panelHeight = materialHeight / 2;
            int tileX = outputX / 32;
            int tileY = outputY / 24;
            int seed = unchecked(tileX * 73856093 ^ tileY * 19349663 ^ palette * 83492791);
            // Read a coherent material patch per tile. The previous prime-number
            // sampling jumped around the source and produced coloured grit.
            // Sand and water must meet without visible cell-sized patches.
            // They therefore share one fixed material phase across every atlas
            // variant. Dense foliage/stone may keep subtle deterministic
            // variation because their silhouettes conceal the tile boundary.
            bool continuousSurface = forcedPanel == 0 || forcedPanel == 2;
            long phaseX = continuousSurface ? localX * 2L : (long)seed + localX * 2L;
            long phaseY = continuousSurface ? localY * 2L : seed / 7L + localY * 2L;
            int sampleX = panel % 3 * panelWidth + PositiveMod(phaseX, panelWidth);
            int sampleY = panel / 3 * panelHeight + PositiveMod(phaseY, panelHeight);
            uint sample = Read(material, materialStride, sampleX, sampleY);
            int sampleBlue = (byte)sample;
            int sampleGreen = (byte)(sample >> 8);
            int sampleRed = (byte)(sample >> 16);
            // Texture supports the original drawing instead of covering it.
            // Dark outline pixels remain clean and readable at small sizes.
            double forcedMix = forcedPanel == 0 ? 1.0 : forcedPanel == 1 ? 0.78 : forcedPanel == 2 ? 0.90 : 0.86;
            double materialMix = forcedPanel >= 0 ? forcedMix : terrain ? 0.70 : 0.05;
            if (forcedPanel < 0 && terrain && (palette == 10 || palette == 11 || palette == 12 || palette == 13)) materialMix = 0.82;
            else if (forcedPanel < 0 && terrain && (palette == 2 || palette == 8 || palette == 9 || palette == 14)) materialMix = 0.76;
            else if (forcedPanel < 0 && terrain && (palette == 1 || palette == 7 || palette == 15)) materialMix = 0.70;
            double borderBlend = forcedPanel >= 0 ? 1.0 : edgeBlend;
            double mix = palette == 0 && forcedPanel < 0
                ? (terrain ? 0.28 : 0) * borderBlend
                : materialMix * borderBlend;
            red = (int)Math.Round(red * (1 - mix) + sampleRed * mix);
            green = (int)Math.Round(green * (1 - mix) + sampleGreen * mix);
            blue = (int)Math.Round(blue * (1 - mix) + sampleBlue * mix);
        }

        // Fine upper-left light and lower-right shade create additional values
        // inside every old pixel without changing its gameplay silhouette.
        int subX = outputX & 1;
        int subY = outputY & 1;
        double light = subX == 0 && subY == 0 ? 1.045 : subX == 1 && subY == 1 ? 0.975 : 1.0;
        if (!terrain) {
            double cellLight = 1.045 - (localX / 31.0 + localY / 23.0) * 0.022;
            light *= cellLight;
        }
        red = Math.Max(0, Math.Min(255, (int)Math.Round(red * light)));
        green = Math.Max(0, Math.Min(255, (int)Math.Round(green * light)));
        blue = Math.Max(0, Math.Min(255, (int)Math.Round(blue * light)));
        return (uint)(blue | green << 8 | red << 16 | alpha << 24);
    }

    private static bool[] ClassifyTerrain(byte[] source, int stride, int width, int height) {
        int columns = (width + 15) / 16;
        int rows = (height + 11) / 12;
        bool[] result = new bool[columns * rows];
        for (int tileY = 0; tileY < rows; tileY++) {
            for (int tileX = 0; tileX < columns; tileX++) {
                int opaque = 0;
                int total = 0;
                int right = Math.Min(width, tileX * 16 + 16);
                int bottom = Math.Min(height, tileY * 12 + 12);
                for (int y = tileY * 12; y < bottom; y++) {
                    for (int x = tileX * 16; x < right; x++) {
                        total++;
                        if ((byte)(Read(source, stride, x, y) >> 24) > 180) opaque++;
                    }
                }
                result[tileY * columns + tileX] = total > 0 && opaque >= total * 0.70;
            }
        }
        return result;
    }

    public static void Build(string input, string materialInput, string output) {
        using (var source = new Bitmap(input))
        using (var materialImage = new Bitmap(materialInput)) {
            int width = source.Width;
            int height = source.Height;
            var sourceRect = new Rectangle(0, 0, width, height);
            var sourceData = source.LockBits(sourceRect, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
            int sourceStride = Math.Abs(sourceData.Stride);
            var sourceBytes = new byte[sourceStride * height];
            Marshal.Copy(sourceData.Scan0, sourceBytes, 0, sourceBytes.Length);
            source.UnlockBits(sourceData);

            var materialRect = new Rectangle(0, 0, materialImage.Width, materialImage.Height);
            var materialData = materialImage.LockBits(materialRect, ImageLockMode.ReadOnly, PixelFormat.Format32bppArgb);
            int materialStride = Math.Abs(materialData.Stride);
            var materialBytes = new byte[materialStride * materialImage.Height];
            Marshal.Copy(materialData.Scan0, materialBytes, 0, materialBytes.Length);
            materialImage.UnlockBits(materialData);
            bool[] terrainTiles = ClassifyTerrain(sourceBytes, sourceStride, width, height);
            int tileColumns = (width + 15) / 16;

            using (var target = new Bitmap(width * 2, height * 2, PixelFormat.Format32bppArgb)) {
                var targetRect = new Rectangle(0, 0, target.Width, target.Height);
                var targetData = target.LockBits(targetRect, ImageLockMode.WriteOnly, PixelFormat.Format32bppArgb);
                int targetStride = Math.Abs(targetData.Stride);
                var targetBytes = new byte[targetStride * target.Height];

                for (int y = 0; y < height; y++) {
                    int tileTop = y / 12 * 12;
                    int tileBottom = Math.Min(height - 1, tileTop + 11);
                    for (int x = 0; x < width; x++) {
                        int tileLeft = x / 16 * 16;
                        int tileRight = Math.Min(width - 1, tileLeft + 15);
                        uint e = Read(sourceBytes, sourceStride, x, y);
                        uint b = Read(sourceBytes, sourceStride, x, y > tileTop ? y - 1 : y);
                        uint d = Read(sourceBytes, sourceStride, x > tileLeft ? x - 1 : x, y);
                        uint f = Read(sourceBytes, sourceStride, x < tileRight ? x + 1 : x, y);
                        uint h = Read(sourceBytes, sourceStride, x, y < tileBottom ? y + 1 : y);
                        uint[] pixels = {
                            d == b && d != h && b != f ? d : e,
                            b == f && b != d && f != h ? f : e,
                            d == h && d != b && h != f ? d : e,
                            h == f && d != h && b != f ? f : e
                        };
                        bool terrain = terrainTiles[(y / 12) * tileColumns + x / 16];
                        int forcedPanel = ForcedMaterialPanel(x / 16, y / 12);
                        Write(targetBytes, targetStride, x * 2, y * 2,
                            Recolor(pixels[0], x * 2, y * 2, terrain, forcedPanel, materialBytes, materialStride, materialImage.Width, materialImage.Height));
                        Write(targetBytes, targetStride, x * 2 + 1, y * 2,
                            Recolor(pixels[1], x * 2 + 1, y * 2, terrain, forcedPanel, materialBytes, materialStride, materialImage.Width, materialImage.Height));
                        Write(targetBytes, targetStride, x * 2, y * 2 + 1,
                            Recolor(pixels[2], x * 2, y * 2 + 1, terrain, forcedPanel, materialBytes, materialStride, materialImage.Width, materialImage.Height));
                        Write(targetBytes, targetStride, x * 2 + 1, y * 2 + 1,
                            Recolor(pixels[3], x * 2 + 1, y * 2 + 1, terrain, forcedPanel, materialBytes, materialStride, materialImage.Width, materialImage.Height));
                    }
                }

                Marshal.Copy(targetBytes, 0, targetData.Scan0, targetBytes.Length);
                target.UnlockBits(targetData);
                target.Save(output, ImageFormat.Png);
            }
        }
    }

    public static void BuildSeamlessTexture(string materialInput, string output, int panel) {
        using (var material = new Bitmap(materialInput)) {
            int panelWidth = material.Width / 3;
            int panelHeight = material.Height / 2;
            var source = new Rectangle(panel % 3 * panelWidth, panel / 3 * panelHeight, panelWidth, panelHeight);
            using (var core = new Bitmap(64, 64, PixelFormat.Format32bppArgb))
            using (var target = new Bitmap(128, 128, PixelFormat.Format32bppArgb)) {
                using (var graphics = Graphics.FromImage(core)) {
                    graphics.InterpolationMode = InterpolationMode.HighQualityBicubic;
                    graphics.PixelOffsetMode = PixelOffsetMode.HighQuality;
                    graphics.DrawImage(material, new Rectangle(0, 0, 64, 64), source, GraphicsUnit.Pixel);
                }
                using (var graphics = Graphics.FromImage(target)) {
                    graphics.InterpolationMode = InterpolationMode.NearestNeighbor;
                    graphics.PixelOffsetMode = PixelOffsetMode.Half;
                    graphics.DrawImage(core, 0, 0, 64, 64);
                    using (var flipX = (Bitmap)core.Clone()) {
                        flipX.RotateFlip(RotateFlipType.RotateNoneFlipX);
                        graphics.DrawImage(flipX, 64, 0, 64, 64);
                    }
                    using (var flipY = (Bitmap)core.Clone()) {
                        flipY.RotateFlip(RotateFlipType.RotateNoneFlipY);
                        graphics.DrawImage(flipY, 0, 64, 64, 64);
                    }
                    using (var flipBoth = (Bitmap)core.Clone()) {
                        flipBoth.RotateFlip(RotateFlipType.RotateNoneFlipXY);
                        graphics.DrawImage(flipBoth, 64, 64, 64, 64);
                    }
                }
                target.Save(output, ImageFormat.Png);
            }
        }
    }
}
'@

Add-Type -TypeDefinition $sourceCode -ReferencedAssemblies System.Drawing
[ToborMaterialBuilder]::Build($sourcePath, $materialPath, $outputPath)
[ToborMaterialBuilder]::BuildSeamlessTexture($materialPath, $groundPath, 0)
[ToborMaterialBuilder]::BuildSeamlessTexture($materialPath, $cavePath, 4)

Add-Type -AssemblyName System.Drawing
foreach ($path in @($outputPath, $groundPath, $cavePath)) {
  $image = [Drawing.Image]::FromFile($path)
  Write-Output ("{0}: {1}x{2}, {3} bytes" -f $path, $image.Width, $image.Height, (Get-Item -LiteralPath $path).Length)
  $image.Dispose()
}
