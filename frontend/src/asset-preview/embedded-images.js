import { TextureLoader } from 'three';

const integer = value => Number.isSafeInteger(value) && value >= 0;
function imageURI(buffer, mimeType) {
  const bytes = new Uint8Array(buffer);
  let text = '';
  for (let offset = 0; offset < bytes.length; offset += 16384) text += String.fromCharCode(...bytes.subarray(offset, offset + 16384));
  return `data:${mimeType};base64,${btoa(text)}`;
}

// The production CSP permits img-src data:, but not fetch(data:) or blob URLs.
// Use HTML images for the catalogue's embedded PNG/JPEG textures, without
// changing GLTFLoader's fixed-file download or its progress callback.
export function embeddedPreviewImages(loader) {
  const manager = loader.manager, images = new TextureLoader(manager);
  let failed = false;
  manager.addHandler(/^data:image\/(?:png|jpeg);base64,/, {
    load(url, onLoad, onProgress, onError) {
      return images.load(url, onLoad, onProgress, error => { failed = true; onError?.(error); });
    },
  });
  manager.onError = () => { failed = true; };
  loader.register(parser => ({
    name: 'SITE_GUARD_PREVIEW_EMBEDDED_IMAGES',
    async beforeRoot() {
      const { buffers, bufferViews = [], images: sources = [] } = parser.json;
      if (!Array.isArray(buffers) || buffers.length !== 1 || buffers[0].uri !== undefined
        || !integer(buffers[0].byteLength)) throw new Error('Preview model buffers must be embedded.');
      if (!Array.isArray(sources)) throw new Error('Invalid preview images.');
      // Check every image before resolving any dependency, including same-origin
      // resource URLs. All supported catalogue models are self-contained GLBs.
      for (const source of sources) {
        const view = bufferViews[source.bufferView];
        if (source.uri !== undefined || !integer(source.bufferView) || !view || view.buffer !== 0
          || !integer(view.byteOffset ?? 0) || !integer(view.byteLength) || view.byteLength === 0
          || (view.byteOffset ?? 0) + view.byteLength > buffers[0].byteLength
          || !['image/png', 'image/jpeg'].includes(source.mimeType)) throw new Error('Preview images must be embedded PNG or JPEG buffers.');
      }
      await Promise.all(sources.map(async source => {
        const buffer = await parser.getDependency('bufferView', source.bufferView);
        if (buffer.byteLength !== bufferViews[source.bufferView].byteLength) throw new Error('Truncated embedded preview image.');
        source.uri = imageURI(buffer, source.mimeType);
        delete source.bufferView;
      }));
    },
  }));
  // GLTFLoader tolerates individual image errors, returning a null texture.
  // Escalate that result so loadAsset can dispose the partial scene and report it.
  return () => { if (failed) throw new Error('Embedded preview image failed to decode.'); };
}
