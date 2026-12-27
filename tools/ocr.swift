// macOS Vision OCR：把整张参考图切片识别，输出 JSON（全图像素坐标）。
// 用法：swift ocr.swift <image> <out.json> [scale]
import Foundation
import Vision
import AppKit

let args = CommandLine.arguments
guard args.count >= 3 else { print("usage: ocr.swift image out.json [scale]"); exit(1) }
let scale = args.count > 3 ? Double(args[3])! : 1.0
guard let img = NSImage(contentsOfFile: args[1]),
      let cg = img.cgImage(forProposedRect: nil, context: nil, hints: nil) else { print("cannot load"); exit(1) }
let W = cg.width, H = cg.height
let tile = 900, step = 700
var results: [[String: Any]] = []
var y = 0
while y < H {
  var x = 0
  while x < W {
    let w = min(tile, W - x), h = min(tile, H - y)
    guard var crop = cg.cropping(to: CGRect(x: x, y: y, width: w, height: h)) else { x += step; continue }
    if scale != 1.0 {
      let nw = Int(Double(w) * scale), nh = Int(Double(h) * scale)
      let ctx = CGContext(data: nil, width: nw, height: nh, bitsPerComponent: 8, bytesPerRow: 0,
                          space: CGColorSpaceCreateDeviceRGB(), bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue)!
      ctx.interpolationQuality = .high
      ctx.draw(crop, in: CGRect(x: 0, y: 0, width: nw, height: nh))
      crop = ctx.makeImage()!
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["zh-Hans", "en-US"]
    req.usesLanguageCorrection = false
    req.minimumTextHeight = 0.004
    try? VNImageRequestHandler(cgImage: crop, options: [:]).perform([req])
    for o in req.results ?? [] {
      guard let c = o.topCandidates(1).first else { continue }
      let b = o.boundingBox
      results.append(["text": c.string, "conf": c.confidence,
        "x": Double(x) + b.minX * Double(w), "y": Double(y) + (1 - b.maxY) * Double(h),
        "w": b.width * Double(w), "h": b.height * Double(h)])
    }
    x += step
  }
  y += step
}
let data = try! JSONSerialization.data(withJSONObject: results, options: [.prettyPrinted])
try! data.write(to: URL(fileURLWithPath: args[2]))
print("\(results.count) text boxes")
