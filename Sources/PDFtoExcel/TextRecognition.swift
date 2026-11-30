//
//  TextRecognition.swift
//  PDFtoExcel
//
//  Text recognition that levels a tilted page before reading it.
//

import CoreGraphics
import Foundation
import OSLog
import Vision

enum TextRecognition {
    private static let logger = Logger(subsystem: "com.pdftoexcel.app", category: "TextRecognition")
    
    /// Recognize the text in a page image, straightening it first if it is
    /// noticeably tilted.
    ///
    /// Vision reads tilted glyphs less reliably than upright ones and will drop
    /// words outright on a badly skewed scan, but the tilt can only be measured
    /// once there is text to measure it from. So the page is read as it stands,
    /// and only if that first pass shows a meaningful tilt is the image levelled
    /// and read again.
    ///
    /// The second reading is kept only when it recovers at least as much text as
    /// the first, so a rotation that happens to hurt cannot make the result
    /// worse than doing nothing.
    ///
    /// - Parameters:
    ///   - image: The rendered page.
    ///   - configure: Applies the caller's recognition settings to each request.
    static func observations(
        in image: CGImage,
        configure: @escaping @Sendable (VNRecognizeTextRequest) -> Void
    ) async throws -> [VNRecognizedTextObservation] {
        let first = try await read(image, configure: configure)
        
        let slope = TextSkew.estimateSlope(of: TextRun.runs(from: first))
        let size = CGSize(width: image.width, height: image.height)
        let angle = TextSkew.angle(forSlope: slope, imageSize: size)
        guard abs(angle) >= TextSkew.rereadThreshold,
              let levelled = TextSkew.levelled(image, byRotating: angle) else {
            return first
        }
        
        let second = try await read(levelled, configure: configure)
        guard second.count >= first.count else {
            logger.debug("Levelled pass recovered less text; keeping the original reading")
            return first
        }
        
        logger.debug("Levelled page by \(angle * 180 / .pi, format: .fixed(precision: 2))°, \(first.count) -> \(second.count) observations")
        return second
    }
    
    /// How long one Vision reading may take before it is treated as stuck.
    ///
    /// A warm reading of a page takes well under a second. The accurate
    /// recogniser's first use after a new build, OS update or cache eviction
    /// compiles a Neural Engine model, which can take most of a minute while
    /// this process sits idle, and Vision gives no progress or error while it
    /// waits. Without a bound, that wait is indistinguishable from a hang and
    /// the window stays on "Processing 0%" for as long as it lasts.
    static let readTimeout: TimeInterval = 15

    /// Vision's synchronous `perform` blocks its thread, so it runs here rather
    /// than on Swift's cooperative pool, where a stuck call would hold one of a
    /// handful of shared threads for good.
    private static let visionQueue = DispatchQueue(
        label: "com.pdftoexcel.vision",
        qos: .userInitiated,
        attributes: .concurrent
    )

    /// Read once at the caller's settings; if that stalls, read again at the
    /// fast level, which needs no model compile.
    private static func read(
        _ image: CGImage,
        configure: @escaping @Sendable (VNRecognizeTextRequest) -> Void
    ) async throws -> [VNRecognizedTextObservation] {
        do {
            return try await boundedRead(image, configure: configure)
        } catch RecognitionError.timedOut {
            logger.error("Text recognition took longer than \(readTimeout, format: .fixed(precision: 0)) s; retrying at the fast level")
            return try await boundedRead(image) { request in
                configure(request)
                request.recognitionLevel = .fast
            }
        }
    }

    /// One Vision reading that gives up after `readTimeout`.
    ///
    /// Vision cannot be cancelled mid-request, so a reading that times out is
    /// abandoned on its thread; its late result, if it ever comes, is dropped.
    private static func boundedRead(
        _ image: CGImage,
        configure: @escaping @Sendable (VNRecognizeTextRequest) -> Void
    ) async throws -> [VNRecognizedTextObservation] {
        try await withCheckedThrowingContinuation { continuation in
            let once = ResumeOnce(continuation)

            visionQueue.async {
                let request = VNRecognizeTextRequest()
                configure(request)
                do {
                    try VNImageRequestHandler(cgImage: image, options: [:]).perform([request])
                    once.resume(with: .success(request.results ?? []))
                } catch {
                    once.resume(with: .failure(error))
                }
            }

            DispatchQueue.global(qos: .utility).asyncAfter(deadline: .now() + readTimeout) {
                once.resume(with: .failure(RecognitionError.timedOut))
            }
        }
    }
}

enum RecognitionError: LocalizedError {
    case timedOut

    var errorDescription: String? {
        switch self {
        case .timedOut:
            return "Text recognition stopped responding. Try the file again, or set Accuracy to Fast in Settings."
        }
    }
}

/// Resumes a continuation exactly once, whichever of the reading and the
/// timeout finishes first.
private final class ResumeOnce<T>: @unchecked Sendable {
    private let lock = NSLock()
    private var continuation: CheckedContinuation<T, Error>?

    init(_ continuation: CheckedContinuation<T, Error>) {
        self.continuation = continuation
    }

    func resume(with result: Result<T, Error>) {
        lock.lock()
        let pending = continuation
        continuation = nil
        lock.unlock()
        pending?.resume(with: result)
    }
}
