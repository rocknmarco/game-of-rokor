param(
  [string]$Source = "public\games\insel-der-ruinen\tileset-original.png",
  [string]$MaterialReference = "artwork\tobor-dream-material-board-v2.png",
  [string]$SurfaceReference = "artwork\tobor-material-board-robot3-v5.png",
  [string]$Output = "public\games\insel-der-ruinen\tileset-robot3-v13.png",
  [string]$GroundOutput = "public\games\insel-der-ruinen\ground-robot3-v13.png",
  [string]$CaveOutput = "public\games\insel-der-ruinen\cave-robot3-v13.png"
)

$ErrorActionPreference = 'Stop'

$sourcePath = (Resolve-Path -LiteralPath $Source).Path
$materialPath = (Resolve-Path -LiteralPath $MaterialReference).Path
$surfacePath = (Resolve-Path -LiteralPath $SurfaceReference).Path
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
        Color.FromArgb(48, 56, 52), Color.FromArgb(255, 226, 103), Color.FromArgb(78, 164, 94),
        Color.FromArgb(177, 169, 148), Color.FromArgb(177, 82, 139), Color.FromArgb(137, 58, 43),
        Color.FromArgb(226, 91, 56), Color.FromArgb(244, 174, 66), Color.FromArgb(128, 218, 108),
        Color.FromArgb(224, 238, 176), Color.FromArgb(48, 188, 187), Color.FromArgb(44, 132, 176),
        Color.FromArgb(99, 219, 219), Color.FromArgb(47, 91, 108), Color.FromArgb(132, 144, 79),
        Color.FromArgb(255, 247, 216)
    };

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

    private static int Channel(uint value, int shift) {
        return (byte)(value >> shift);
    }

    private static uint ReadPanel(
        byte[] bytes,
        int stride,
        int panelLeft,
        int panelTop,
        int panelWidth,
        int panelHeight,
        int x,
        int y
    ) {
        return Read(
            bytes,
            stride,
            panelLeft + PositiveMod(x - panelLeft, panelWidth),
            panelTop + PositiveMod(y - panelTop, panelHeight)
        );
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
        if (tileY == 2 && tileX <= 4) return 7;                         // chroma-keyed walkable sand
        if (tileY == 6 && tileX <= 8) return 2;                         // water
        if (tileY == 0 && tileX >= 10) return 3;                        // brick walls
        if (tileY == 1 && tileX == 10) return 3;                        // hard wall
        if (tileY == 10 && tileX >= 2 && tileX <= 6) return 6;          // chroma-keyed limestone sand walls
        if (tileY == 6 && tileX == 10) return 6;                        // hard sand wall
        if (tileY == 11 && tileX >= 3 && tileX <= 7) return 4;          // dark walls
        if (tileY == 10 && tileX == 14) return 0;                       // path
        if (tileY == 11 && tileX >= 13) return 7;                       // chroma-keyed sand decoration
        if ((tileY == 12 || tileY == 13) && tileX >= 13) return 6;      // blocking hard sand / limestone
        if (tileY == 14 && tileX <= 3) return 1;                        // island plants
        if (tileY == 14 && tileX >= 14) return 6;                       // hard sand corners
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

    private static Color TerrainColor(int panel, int palette) {
        // Preserve every original Tobor pixel role. Only its colour is replaced
        // by the matching value from the new sunny material study. Because no
        // per-tile image crop is used, all original edge transitions continue
        // to meet exactly as designed.
        if (panel == 1) {
            Color[] foliage = {
                Color.FromArgb(13, 69, 54), Color.FromArgb(230, 221, 72),
                Color.FromArgb(35, 126, 74), Color.FromArgb(97, 132, 91),
                Color.FromArgb(170, 87, 157), Color.FromArgb(105, 73, 42),
                Color.FromArgb(225, 83, 68), Color.FromArgb(210, 158, 53),
                Color.FromArgb(82, 194, 74), Color.FromArgb(180, 225, 112),
                Color.FromArgb(43, 154, 111), Color.FromArgb(24, 104, 82),
                Color.FromArgb(72, 178, 136), Color.FromArgb(14, 65, 54),
                Color.FromArgb(101, 123, 55), Color.FromArgb(239, 244, 190)
            };
            return foliage[palette];
        }
        if (panel == 2) {
            Color[] water = {
                Color.FromArgb(14, 105, 137), Color.FromArgb(255, 239, 151),
                Color.FromArgb(90, 202, 165), Color.FromArgb(174, 226, 218),
                Color.FromArgb(196, 111, 176), Color.FromArgb(134, 79, 72),
                Color.FromArgb(224, 102, 82), Color.FromArgb(245, 183, 82),
                Color.FromArgb(113, 221, 180), Color.FromArgb(205, 244, 211),
                Color.FromArgb(35, 184, 197), Color.FromArgb(30, 139, 181),
                Color.FromArgb(102, 218, 227), Color.FromArgb(20, 99, 137),
                Color.FromArgb(76, 133, 105), Color.FromArgb(232, 255, 239)
            };
            return water[palette];
        }
        if (panel == 3 || panel == 6) {
            Color[] masonry = {
                Color.FromArgb(91, 55, 43), Color.FromArgb(247, 205, 112),
                Color.FromArgb(105, 143, 75), Color.FromArgb(183, 139, 97),
                Color.FromArgb(171, 94, 124), Color.FromArgb(135, 59, 45),
                Color.FromArgb(210, 88, 61), Color.FromArgb(232, 151, 75),
                Color.FromArgb(128, 181, 93), Color.FromArgb(208, 221, 158),
                Color.FromArgb(72, 151, 137), Color.FromArgb(71, 100, 115),
                Color.FromArgb(105, 160, 161), Color.FromArgb(53, 72, 76),
                Color.FromArgb(117, 112, 64), Color.FromArgb(248, 220, 168)
            };
            Color color = masonry[palette];
            if (panel == 6) {
                return Color.FromArgb(
                    Math.Min(255, color.R + 12),
                    Math.Min(255, color.G + 10),
                    Math.Min(255, color.B + 7)
                );
            }
            return color;
        }
        if (panel == 4) {
            Color[] limestone = {
                Color.FromArgb(67, 69, 61), Color.FromArgb(237, 208, 119),
                Color.FromArgb(103, 139, 69), Color.FromArgb(170, 154, 119),
                Color.FromArgb(137, 105, 125), Color.FromArgb(137, 91, 67),
                Color.FromArgb(180, 111, 75), Color.FromArgb(202, 151, 88),
                Color.FromArgb(133, 170, 92), Color.FromArgb(208, 220, 163),
                Color.FromArgb(104, 157, 144), Color.FromArgb(100, 119, 119),
                Color.FromArgb(132, 165, 158), Color.FromArgb(73, 82, 79),
                Color.FromArgb(119, 123, 75), Color.FromArgb(239, 225, 188)
            };
            return limestone[palette];
        }
        if (panel == 0 || panel == 7) {
            Color[] sand = {
                Color.FromArgb(132, 106, 72), Color.FromArgb(249, 213, 115),
                Color.FromArgb(89, 153, 91), Color.FromArgb(186, 172, 139),
                Color.FromArgb(179, 113, 157), Color.FromArgb(142, 87, 59),
                Color.FromArgb(216, 105, 71), Color.FromArgb(238, 169, 82),
                Color.FromArgb(129, 203, 105), Color.FromArgb(221, 229, 169),
                Color.FromArgb(86, 177, 158), Color.FromArgb(77, 124, 151),
                Color.FromArgb(115, 188, 187), Color.FromArgb(58, 86, 98),
                Color.FromArgb(134, 133, 78), Color.FromArgb(255, 244, 211)
            };
            return sand[palette];
        }
        if (panel == 5) {
            Color[] wood = {
                Color.FromArgb(58, 46, 34), Color.FromArgb(242, 196, 83),
                Color.FromArgb(91, 139, 72), Color.FromArgb(154, 125, 91),
                Color.FromArgb(153, 83, 126), Color.FromArgb(102, 55, 37),
                Color.FromArgb(178, 78, 45), Color.FromArgb(205, 128, 52),
                Color.FromArgb(120, 187, 87), Color.FromArgb(205, 218, 150),
                Color.FromArgb(63, 145, 132), Color.FromArgb(57, 92, 108),
                Color.FromArgb(99, 171, 164), Color.FromArgb(45, 64, 70),
                Color.FromArgb(110, 108, 60), Color.FromArgb(239, 218, 170)
            };
            return wood[palette];
        }
        return TargetPalette[palette];
    }

    private static bool SampleTileMaterial(
        byte[] material,
        int stride,
        int width,
        int height,
        int panel,
        int localX,
        int localY,
        out int red,
        out int green,
        out int blue
    ) {
        int column;
        int row;
        if (panel == 1) { column = 0; row = 0; }
        else if (panel == 2) { column = 1; row = 0; }
        else if (panel == 3 || panel == 6) { column = 0; row = 1; }
        else if (panel == 4) { column = 1; row = 1; }
        else {
            red = green = blue = 0;
            return false;
        }

        int panelWidth = width / 2;
        int panelHeight = height / 2;
        int panelLeft = column * panelWidth;
        int panelTop = row * panelHeight;
        int requestedWidth = panel == 1 ? 130 : panel == 2 ? 384 : 96;
        int requestedHeight = panel == 1 ? 110 : panel == 2 ? 240 : 72;
        int windowWidth = Math.Min(requestedWidth, panelWidth / 3);
        int windowHeight = Math.Min(requestedHeight, panelHeight / 3);
        int originX = panel == 1
            ? panelLeft + panelWidth * 30 / 100
            : panelLeft + (panelWidth - windowWidth) / 2;
        int originY = panel == 1
            ? panelTop + panelHeight * 2 / 100
            : panelTop + (panelHeight - windowHeight) / 2;
        double u = localX / 31.0;
        double v = localY / 23.0;

        // Seamless wrap blend: at u/v == 0 and 1 the same material point is
        // produced exactly. Therefore the left/right and top/bottom edges of
        // every generated 32x24 HD tile are identical without mirroring a
        // room-sized picture across the map.
        uint a = ReadPanel(
            material,
            stride,
            panelLeft,
            panelTop,
            panelWidth,
            panelHeight,
            originX + (int)Math.Round(u * windowWidth),
            originY + (int)Math.Round(v * windowHeight)
        );
        uint b = ReadPanel(
            material,
            stride,
            panelLeft,
            panelTop,
            panelWidth,
            panelHeight,
            originX + (int)Math.Round((u - 1) * windowWidth),
            originY + (int)Math.Round(v * windowHeight)
        );
        uint c = ReadPanel(
            material,
            stride,
            panelLeft,
            panelTop,
            panelWidth,
            panelHeight,
            originX + (int)Math.Round(u * windowWidth),
            originY + (int)Math.Round((v - 1) * windowHeight)
        );
        uint d = ReadPanel(
            material,
            stride,
            panelLeft,
            panelTop,
            panelWidth,
            panelHeight,
            originX + (int)Math.Round((u - 1) * windowWidth),
            originY + (int)Math.Round((v - 1) * windowHeight)
        );

        double topRed = Channel(a, 16) * (1 - u) + Channel(b, 16) * u;
        double topGreen = Channel(a, 8) * (1 - u) + Channel(b, 8) * u;
        double topBlue = Channel(a, 0) * (1 - u) + Channel(b, 0) * u;
        double bottomRed = Channel(c, 16) * (1 - u) + Channel(d, 16) * u;
        double bottomGreen = Channel(c, 8) * (1 - u) + Channel(d, 8) * u;
        double bottomBlue = Channel(c, 0) * (1 - u) + Channel(d, 0) * u;
        double seamlessRed = topRed * (1 - v) + bottomRed * v;
        double seamlessGreen = topGreen * (1 - v) + bottomGreen * v;
        double seamlessBlue = topBlue * (1 - v) + bottomBlue * v;

        // The outer six HD pixels remain mathematically seamless. Toward the
        // middle, fade back to the unblended source patch so a tile contains a
        // recognizable crown, brick group or rock facet instead of a soft
        // average. This is the same principle as the original Tobor pieces:
        // strict shared borders, expressive independent centres.
        double edgeX = Math.Min(localX, 31 - localX) / 6.0;
        double edgeY = Math.Min(localY, 23 - localY) / 6.0;
        double interior = Math.Max(0, Math.Min(1, Math.Min(edgeX, edgeY)));
        interior = interior * interior * (3 - 2 * interior);
        // Water needs a calm, almost continuous field. A strong raw centre
        // makes the same wave patch reappear as a visible rectangle in every
        // map cell, so only the seamless blend is allowed to dominate there.
        double rawStrength = panel == 2 ? 0.035 : panel == 1 ? 0.92 : 0.78;
        double rawMix = interior * rawStrength;
        red = (int)Math.Round(seamlessRed * (1 - rawMix) + Channel(a, 16) * rawMix);
        green = (int)Math.Round(seamlessGreen * (1 - rawMix) + Channel(a, 8) * rawMix);
        blue = (int)Math.Round(seamlessBlue * (1 - rawMix) + Channel(a, 0) * rawMix);
        return true;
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
        if ((forcedPanel == 6 || forcedPanel == 7) && palette == 15) return 0;

        Color target = forcedPanel >= 0
            ? TerrainColor(forcedPanel, palette)
            : TargetPalette[palette];
        int red = target.R;
        int green = target.G;
        int blue = target.B;
        int localX = outputX % 32;
        int localY = outputY % 24;

        int materialRed;
        int materialGreen;
        int materialBlue;
        if (SampleTileMaterial(
            material,
            materialStride,
            materialWidth,
            materialHeight,
            forcedPanel,
            localX,
            localY,
            out materialRed,
            out materialGreen,
            out materialBlue
        )) {
            double materialMix = forcedPanel == 2 ? 0.46
                : forcedPanel == 1 ? 0.74
                : forcedPanel == 4 ? 0.68
                : 0.62;
            red = (int)Math.Round(red * (1 - materialMix) + materialRed * materialMix);
            green = (int)Math.Round(green * (1 - materialMix) + materialGreen * materialMix);
            blue = (int)Math.Round(blue * (1 - materialMix) + materialBlue * materialMix);
        }

        // Two-by-two light modelling sharpens every legacy source pixel while
        // keeping its footprint identical. Since it depends only on the source
        // pixel, not on the tile index, adjoining tiles remain compatible.
        int subX = outputX & 1;
        int subY = outputY & 1;
        double light = subX == 0 && subY == 0
            ? 1.06
            : subX == 1 && subY == 1 ? 0.955 : 1.0;
        if (forcedPanel == 2) {
            // Periodic low-contrast caustics meet with the same value and
            // derivative on every edge. They read as water movement instead
            // of a repeated 32x24 checker.
            double u = localX / 31.0;
            double v = localY / 23.0;
            double wave = Math.Sin((u * 2.0 + v) * Math.PI * 2.0);
            double crossWave = Math.Sin((u - v * 2.0) * Math.PI * 2.0);
            light = 1.0 + wave * 0.018 + crossWave * 0.012;
        }
        if (!terrain) {
            light *= 1.035 - (localX / 31.0 + localY / 23.0) * 0.018;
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
[ToborMaterialBuilder]::BuildSeamlessTexture($surfacePath, $groundPath, 0)
[ToborMaterialBuilder]::BuildSeamlessTexture($surfacePath, $cavePath, 4)

Add-Type -AssemblyName System.Drawing
foreach ($path in @($outputPath, $groundPath, $cavePath)) {
  $image = [Drawing.Image]::FromFile($path)
  Write-Output ("{0}: {1}x{2}, {3} bytes" -f $path, $image.Width, $image.Height, (Get-Item -LiteralPath $path).Length)
  $image.Dispose()
}
