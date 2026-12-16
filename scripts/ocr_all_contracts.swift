import Foundation
import PDFKit
import Vision
import AppKit

func ocrFullPDF(inputPath: String, outputPath: String) {
    guard let doc = PDFDocument(url: URL(fileURLWithPath: inputPath)) else {
        print("Cannot open \(inputPath)")
        return
    }
    
    print("Processing \(inputPath) (\(doc.pageCount) pages) -> \(outputPath)")
    var fullText = ""
    
    for pageIndex in 0..<doc.pageCount {
        autoreleasepool {
            guard let page = doc.page(at: pageIndex) else { return }
            let pageRect = page.bounds(for: .mediaBox)
            let targetSize = NSSize(width: pageRect.width * 2.0, height: pageRect.height * 2.0)
            let image = page.thumbnail(of: targetSize, for: .mediaBox)
            
            guard let tiffData = image.tiffRepresentation,
                  let bitmap = NSBitmapImageRep(data: tiffData),
                  let cgImage = bitmap.cgImage else {
                print("Failed to get CGImage for page \(pageIndex + 1)")
                return
            }
            
            let request = VNRecognizeTextRequest()
            request.recognitionLevel = .accurate
            request.recognitionLanguages = ["vi-VN", "en-US"]
            request.usesLanguageCorrection = true
            
            let handler = VNImageRequestHandler(cgImage: cgImage, options: [:])
            do {
                try handler.perform([request])
                guard let observations = request.results else { return }
                let text = observations.compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n")
                fullText += "\n\n==================== TRANG \(pageIndex + 1) ====================\n\n"
                fullText += text
                print("Completed page \(pageIndex + 1)/\(doc.pageCount)")
            } catch {
                print("OCR error on page \(pageIndex + 1): \(error)")
            }
        }
    }
    
    do {
        try fullText.write(toFile: outputPath, atomically: true, encoding: .utf8)
        print("Successfully saved full OCR text to \(outputPath) (Length: \(fullText.count) chars)")
    } catch {
        print("Error saving output to \(outputPath): \(error)")
    }
}

ocrFullPDF(inputPath: "+HĐ+TT3B Hoàng Cầu.pdf", outputPath: "data/contract_vinfast_2026_full.txt")
ocrFullPDF(inputPath: "HĐ ĐLPP HOÀNG CẦU.pdf", outputPath: "data/contract_vinfast_2025_full.txt")
