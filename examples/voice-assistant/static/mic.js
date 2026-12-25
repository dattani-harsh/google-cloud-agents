class Mic extends AudioWorkletProcessor {
  constructor() { super(); this.buffer = []; }
  process([input]) {
    if (input[0]) for (const s of input[0]) this.buffer.push(Math.max(-1, Math.min(1, s)) * 32767);
    if (this.buffer.length >= 1600) {
      const pcm = Int16Array.from(this.buffer.splice(0));
      this.port.postMessage(pcm.buffer, [pcm.buffer]);
    }
    return true;
  }
}
registerProcessor("mic", Mic);
