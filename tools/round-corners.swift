// Clip PNGs to a continuous rounded rectangle with transparent corners.
// Usage: swift round.swift RADIUS_PX file.png [file.png ...]
import AppKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

let args = CommandLine.arguments
guard args.count >= 3, let radius = Double(args[1]) else {
    fputs("usage: round.swift RADIUS file.png...\n", stderr); exit(2)
}
for path in args.dropFirst(2) {
    let url = URL(fileURLWithPath: path)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
          let image = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
        fputs("cannot read \(path)\n", stderr); exit(1)
    }
    let w = image.width, h = image.height
    // Small tiles are rendered from a narrower page, so they get a smaller radius.
    let r = CGFloat(w > 1600 ? radius : radius * 0.8)
    guard let ctx = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0,
                              space: CGColorSpace(name: CGColorSpace.sRGB)!,
                              bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { exit(1) }
    let rect = CGRect(x: 0, y: 0, width: w, height: h)
    let shape = NSBezierPath(roundedRect: rect, xRadius: r, yRadius: r).cgPath
    ctx.addPath(shape)
    ctx.clip()
    ctx.draw(image, in: rect)
    guard let result = ctx.makeImage(),
          let dest = CGImageDestinationCreateWithURL(url as CFURL, UTType.png.identifier as CFString, 1, nil) else { exit(1) }
    CGImageDestinationAddImage(dest, result, nil)
    guard CGImageDestinationFinalize(dest) else { fputs("cannot write \(path)\n", stderr); exit(1) }
    print("\(url.lastPathComponent) \(w)x\(h) r=\(Int(r))")
}
