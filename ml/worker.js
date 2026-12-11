// Food spotter worker: runs the TinyCLIP image model off the main thread so the page stays responsive.
// Messages in:  {type:'init', model:ArrayBuffer, wasm:ArrayBuffer}  then  {type:'run', pixels:Float32Array, n:Number}
// Messages out: {type:'ready'} | {type:'result', embeds:Float32Array, dim:Number} | {type:'error', message:String}
importScripts('ort.wasm.min.js');

var session = null;

self.onmessage = async function (e) {
  var msg = e.data;
  try {
    if (msg.type === 'init') {
      if (!session) {
        ort.env.wasm.numThreads = 1;              // GitHub Pages can't enable cross-origin isolation, so no threads
        ort.env.wasm.wasmPaths = new URL('./', self.location.href).href;
        ort.env.wasm.wasmBinary = msg.wasm;       // already downloaded and cached by the page
        session = await ort.InferenceSession.create(new Uint8Array(msg.model), {
          executionProviders: ['wasm'],
          graphOptimizationLevel: 'all'
        });
      }
      self.postMessage({ type: 'ready' });
    } else if (msg.type === 'run') {
      var input = new ort.Tensor('float32', msg.pixels, [msg.n, 3, 224, 224]);
      var out = await session.run({ pixel_values: input });
      var t = out.image_embeds;
      var embeds = new Float32Array(t.data);
      self.postMessage({ type: 'result', embeds: embeds, dim: t.dims[1] }, [embeds.buffer]);
    }
  } catch (err) {
    self.postMessage({ type: 'error', message: String(err && err.message || err) });
  }
};
