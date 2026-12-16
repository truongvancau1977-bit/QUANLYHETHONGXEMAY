import Foundation
import PDFKit
import Vision
import AppKit

func ocrPDF(path: String, maxPages: Int = 3) {
    guard let doc = PDFDocument(url: URL(fileURLWithPath: path)) else {
        print("Cannot open \(path)")
        return
    }
    
    print("==================================================")
    print("FILE: \(path) (Total pages: \(doc.pageCount))")
    print("==================================================")
    
    let pagesToProcess = min(maxPages, doc.pageCount)
    for pageIndex in 0..<pagesToProcess {
        guard let page = doc.page(at: pageIndex) else { continue }
        let pageRect = page.bounds(for: .mediaBox)
        // Scale for high quality OCR
        let targetSize = NSSize(width: pageRect.width * 2.0, height: pageRect.height * 2.0)
        let image = page.thumbnail(of: targetSize, for: .mediaBox)
        
        guard let tiffData = image.tiffRepresentation,
              let bitmap = NSBitmapImageRep(data: tiffData),
              let cgImage = bitmap.cgImage else {
            print("Failed to get CGImage for page \(pageIndex + 1)")
            continue
        }
        
        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.recognitionLanguages = ["vi-VN", "en-US"]
        request.usesLanguageCorrection = true
        
        let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
        do {
            try handler.perform([request])
            guard let observations = request.results else { continue }
            let text = observations.compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
            print("--- PAGE \(pageIndex + 1) ---")
            print(text.prefix(600))
            print("...\n")
        } catch {
            print("OCR failed on page \(pageIndex + 1): \(error)")
        }
    }
}

ocrPDF(path: "+HĐ+TT3B Hoàng Cầu.pdf", maxPages: 2)
ocrPDF(path: "HĐ ĐLPP HOÀNG CẦU.pdf", maxPages: 2)
