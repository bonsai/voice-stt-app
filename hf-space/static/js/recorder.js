/**
 * Simple Audio Recorder for Voice STT App
 * Refactored to use AudioWorklet (avoiding deprecated ScriptProcessorNode)
 */

let audioContext = null;
let workletLoaded = false;

async function initAudioContext() {
  if (!audioContext) {
    audioContext = new (window.AudioContext || window.webkitAudioContext)();
  }
  
  if (!workletLoaded) {
    // Load the AudioWorklet processor
    // Note: The path must be accessible from the browser
    await audioContext.audioWorklet.addModule('/static/js/worklet-processor.js');
    workletLoaded = true;
  }

  if (audioContext.state === 'suspended') {
    await audioContext.resume();
  }
  return audioContext;
}

export async function recordAudio(duration = 2000) {
  await initAudioContext();

  try {
    const stream = await navigator.mediaDevices.getUserMedia({
      audio: {
        echoCancellation: false,
        noiseSuppression: false,
        sampleRate: 44100
      }
    });

    const source = audioContext.createMediaStreamSource(stream);
    
    // Create AudioWorkletNode
    const recorderNode = new AudioWorkletNode(audioContext, 'recorder-processor');
    let samples = [];

    // Receive data from the worklet
    recorderNode.port.onmessage = (event) => {
      samples.push(...event.data);
    };

    source.connect(recorderNode);
    // AudioWorkletNode doesn't necessarily need to be connected to destination 
    // unless we want to hear the input (which we don't for recording).
    // However, some browsers might not run the processor if it's not in the graph to destination.
    // recorderNode.connect(audioContext.destination);

    return new Promise((resolve) => {
      setTimeout(() => {
        stream.getTracks().forEach((track) => track.stop());
        recorderNode.disconnect();
        source.disconnect();
        resolve(new Float32Array(samples));
      }, duration);
    });
  } catch (error) {
    console.error("Audio recording error:", error);
    throw new Error("Failed to access microphone.");
  }
}

export function hasVoiceActivity(samples, threshold = 0.015) {
  let sum = 0;
  for (let i = 0; i < samples.length; i++) {
    sum += samples[i] * samples[i];
  }
  const rms = Math.sqrt(sum / samples.length);
  return rms > threshold;
}
