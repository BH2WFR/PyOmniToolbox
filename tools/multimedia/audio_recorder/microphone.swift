// Fallback for an undeclared Python host during the first microphone request.
// No device opens until the parent confirms the original action is still valid.
import AVFoundation
import Foundation

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data((message + "\n").utf8))
    exit(1)
}

final class Microphone: NSObject, AVCaptureAudioDataOutputSampleBufferDelegate {
    private let session = AVCaptureSession()
    private let queue = DispatchQueue(label: "audio.microphone")
    private let rate: Double
    private let channels: Int

    init(rate: Double, channels: Int) {
        self.rate = rate
        self.channels = channels
    }

    func start(_ uid: String) throws {
        guard let device = AVCaptureDevice(uniqueID: uid), device.hasMediaType(.audio) else {
            fail("The selected microphone disconnected.")
        }
        let input = try AVCaptureDeviceInput(device: device)
        guard session.canAddInput(input) else { fail("Cannot open the selected microphone.") }
        session.addInput(input)
        let output = AVCaptureAudioDataOutput()
        output.audioSettings = [
            AVFormatIDKey: kAudioFormatLinearPCM, AVSampleRateKey: rate,
            AVNumberOfChannelsKey: channels, AVLinearPCMBitDepthKey: 32,
            AVLinearPCMIsFloatKey: true, AVLinearPCMIsBigEndianKey: false,
            AVLinearPCMIsNonInterleaved: false,
        ]
        output.setSampleBufferDelegate(self, queue: queue)
        guard session.canAddOutput(output) else { fail("Unsupported microphone format.") }
        session.addOutput(output)
        let center = NotificationCenter.default
        center.addObserver(forName: AVCaptureSession.runtimeErrorNotification, object: session, queue: nil) { note in
            fail((note.userInfo?[AVCaptureSessionErrorKey] as? Error)?.localizedDescription ?? "Microphone failed.")
        }
        center.addObserver(forName: AVCaptureDevice.wasDisconnectedNotification, object: device, queue: nil) { _ in
            fail("The selected microphone disconnected.")
        }
        session.startRunning()
        guard session.isRunning else { fail("Cannot start microphone capture.") }
    }

    func captureOutput(_ output: AVCaptureOutput, didOutput buffer: CMSampleBuffer,
                       from connection: AVCaptureConnection) {
        guard buffer.isValid, buffer.numSamples > 0 else { return }
        guard let format = buffer.formatDescription?.audioStreamBasicDescription,
              format.mFormatID == kAudioFormatLinearPCM, format.mSampleRate == rate,
              format.mChannelsPerFrame == channels, format.mBytesPerFrame == 4 * channels,
              format.mFormatFlags & kAudioFormatFlagIsFloat != 0, let block = buffer.dataBuffer
        else { fail("Unexpected microphone format.") }
        var bytes = Data(count: buffer.numSamples * channels * 4)
        let status = bytes.withUnsafeMutableBytes { raw in
            CMBlockBufferCopyDataBytes(block, atOffset: 0, dataLength: raw.count, destination: raw.baseAddress!)
        }
        guard status == noErr else { fail("Cannot copy microphone samples.") }
        do { try FileHandle.standardOutput.write(contentsOf: bytes) }
        catch { exit(0) }
    }
}

guard Bundle.main.object(forInfoDictionaryKey: "NSMicrophoneUsageDescription") != nil else {
    fail("The microphone helper is missing its usage description.")
}
let permission = AVCaptureDevice.authorizationStatus(for: .audio)
if permission == .notDetermined {
    let completed = DispatchSemaphore(value: 0)
    AVCaptureDevice.requestAccess(for: .audio) { _ in completed.signal() }
    completed.wait()
}
guard AVCaptureDevice.authorizationStatus(for: .audio) == .authorized else {
    fail("Allow microphone access in System Settings → Privacy & Security → Microphone.")
}
FileHandle.standardOutput.write(Data("READY\n".utf8))
guard let uid = readLine(), let rateText = readLine(), let rate = Double(rateText),
      let countText = readLine(), let count = Int(countText), rate > 0, count > 0 else { exit(0) }
let microphone = Microphone(rate: rate, channels: count)
do { try microphone.start(uid) }
catch { fail(error.localizedDescription) }
FileHandle.standardInput.readabilityHandler = { file in
    if file.availableData.isEmpty { exit(0) }
}
withExtendedLifetime(microphone) { RunLoop.main.run() }
