'use strict'
// The microphone, for the humming page and the singing page. Every block comes with the moment its first sample was heard, on the same clock the band plays by.

// a phone or laptop turns wireless headphones into a telephone if it uses their microphone, so use its own when there is one
async function openMic(phones) {
  if (!navigator.mediaDevices?.getUserMedia) throw Object.assign(Error(), { say: 'This browser won’t share its microphone. Open the page in Safari or Chrome.' })
  const ask = more => navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: !phones, noiseSuppression: false, autoGainControl: false, channelCount: 1, ...more } })
  let stream = await ask({})
  const all = (await navigator.mediaDevices.enumerateDevices()).filter(d => d.kind === 'audioinput')
  const using = stream.getAudioTracks()[0].label
  const own = all.find(d => /built-?in|macbook|iphone|ipad|internal/i.test(d.label))
  if (own && /airpod|bluetooth|buds|beats|headset|hands-?free|wh-|wf-/i.test(using)) {
    stream.getTracks().forEach(t => t.stop())
    stream = await ask({ deviceId: { exact: own.deviceId } })
  }
  return stream
}

const recorders = new WeakSet()
// hear(when, samples, last): called about twelve times a second until stop(), and once more with last set
async function openTape(ctx, phones, hear) {
  const stream = await openMic(phones)
  if (!recorders.has(ctx)) {
    const code = 'class Tape extends AudioWorkletProcessor{constructor(){super();this.x=new Float32Array(4096);this.i=0;this.port.onmessage=()=>{this.done=1}}process(q){const a=q[0][0];if(!a)return !this.done;if(!this.i)this.t=currentTime;this.x.set(a,this.i);this.i+=a.length;if(this.i>=4096||this.done){this.port.postMessage([this.t,this.x.slice(0,this.i),!!this.done]);this.i=0}return !this.done}}registerProcessor("tape",Tape)'
    await ctx.audioWorklet.addModule('data:text/javascript;base64,' + btoa(code))
    recorders.add(ctx)
  }
  let src = ctx.createMediaStreamSource(stream)
  const node = new AudioWorkletNode(ctx, 'tape', { channelCount: 1, channelCountMode: 'explicit' }), mute = ctx.createGain()
  let open = true
  // The microphone and the headphones each keep their own time. Joined for about five minutes, one has run far enough from the other that a sliver of every block is scrambled, and it gets worse: join them anew for every line
  const fresh = () => { if (open) { src.disconnect(); src = ctx.createMediaStreamSource(stream); src.connect(node) } }
  const close = () => {
    if (!open) return
    open = false
    src.disconnect(); node.disconnect(); mute.disconnect()
    stream.getTracks().forEach(k => k.stop())
    hear(0, new Float32Array(0), true)
  }
  mute.gain.value = 0
  src.connect(node).connect(mute).connect(ctx.destination)
  node.port.onmessage = ({ data: [t, x, last] }) => { if (open) { hear(t, x, false); if (last) close() } }
  return { fresh, label: stream.getAudioTracks()[0].label || 'on', rate: ctx.sampleRate, late: (ctx.outputLatency || 0) + (ctx.baseLatency || 0), stop() { node.port.postMessage(0); setTimeout(close, 400) } }
}

const micTrouble = e => e.say || (e.name === 'NotAllowedError' ? 'The microphone is blocked. Allow it for this page, then tap again.' : `The microphone didn’t open: ${e.message}`)
const pcm = x => Int16Array.from(x, v => Math.max(-1, Math.min(1, v)) * 32767)
function wav(parts, rate) {
  const bytes = 2 * parts.reduce((n, p) => n + p.length, 0), head = new DataView(new ArrayBuffer(44)), text = (o, s) => [...s].forEach((c, i) => head.setUint8(o + i, c.charCodeAt(0)))
  text(0, 'RIFF'); head.setUint32(4, 36 + bytes, true); text(8, 'WAVEfmt '); head.setUint32(16, 16, true); head.setUint32(20, 65537, true)
  head.setUint32(24, rate, true); head.setUint32(28, rate * 2, true); head.setUint32(32, 1048578, true); text(36, 'data'); head.setUint32(40, bytes, true)
  return new Blob([head, ...parts], { type: 'audio/wav' })
}
