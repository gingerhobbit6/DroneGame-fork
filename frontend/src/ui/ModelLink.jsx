import { ASSETS } from '../asset-preview/catalogue.js';

export function ModelLink({ id, children = 'View 3D model' }) {
  const key = id === 'themis' ? 'mule' : id;
  if (!Object.hasOwn(ASSETS, key)) return null;
  return <a className="model-link" href={ASSETS[key].href} target="_blank" rel="noopener" title="Open the 3D model in a new tab">{children}</a>;
}

export function ModelCatalogueLink() {
  return <a className="model-link" href="/drones.html" target="_blank" rel="noopener" title="Open the model catalogue in a new tab">Model catalogue</a>;
}
