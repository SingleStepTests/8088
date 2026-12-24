// Trunk's no-modules worker wrapper; the actual logic lives in Rust.
const suffix = self.location.search || "";
importScripts(`moo-browser-worker.js${suffix}`);
wasm_bindgen(`moo-browser-worker_bg.wasm${suffix}`).catch(error => {
  self.postMessage(JSON.stringify({id: 0, result: {Err: `Worker initialization failed: ${error}`}}));
});
