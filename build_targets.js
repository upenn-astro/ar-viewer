import fs from 'fs';
import path from 'path';
import { loadImage } from 'canvas';
import { OfflineCompiler } from './mindar_src/offline-compiler.js';

const CONTENT_PATH = process.argv[2] || process.env.AR_PATH || '';

if (!CONTENT_PATH) {
  console.error('Error: No content path provided!');
  console.error('Usage: node build_targets.js <path_to_content_folder>');
  console.error('Example: node build_targets.js content/royal');
  process.exit(1);
}
const IMAGES_DIR = path.join(CONTENT_PATH, 'targets'); // Creates the path to the folder containing the target images
const OUTPUT_MIND = path.join(CONTENT_PATH, 'targets.mind'); // Creates the path to the outputted .mind file

async function buildTargets() {
  if (!fs.existsSync(IMAGES_DIR)) { // Check if the image directory exists
  console.error(`${IMAGES_DIR} does not exist. Pass a content pack path, e.g.:\n   node build_targets.js content/act_so`);
  process.exitCode = 1; 
  return;
}

console.log(`Content pack: ${CONTENT_PATH}`);

  // 1. Read image files and sort alphabetically
  const imageFiles = fs.readdirSync(IMAGES_DIR)
    .filter(file => /\.(jpg|jpeg|png)$/i.test(file))
    .sort((a, b) => a.localeCompare(b, undefined, { numeric: true, sensitivity: 'base' }));

  if (imageFiles.length === 0) {
    console.error(`No image files (.jpg, .png) found in ${IMAGES_DIR}`);
    return;
  }

  console.log(`🔍 Found ${imageFiles.length} images in ${IMAGES_DIR}. Assigning indices:`);
  imageFiles.forEach((file, index) => {
    console.log(`   [Target Index ${index}] -> ${file}`);
  });

  // 2. Load image files into Canvas Image objects
  console.log('Loading image files into memory...');
  const loadedImages = await Promise.all(
    imageFiles.map(file => loadImage(path.join(IMAGES_DIR, file)))
  );

  // 3. Compile with MindAR
  console.log('\Compiling .mind file...');
  const compiler = new OfflineCompiler();

  await compiler.compileImageTargets(loadedImages, (progress) => {
    console.log(`   Progress: ${progress.toFixed(1)}%`);
  });

  // 4. Export binary file to static/
  const buffer = compiler.exportData();
  
  const outputDir = path.dirname(OUTPUT_MIND);
  if (!fs.existsSync(outputDir)) {
    fs.mkdirSync(outputDir, { recursive: true });
  }

  fs.writeFileSync(OUTPUT_MIND, buffer);
  console.log(`Compilation complete! Saved to ${OUTPUT_MIND}`);
}

buildTargets().catch(console.error);