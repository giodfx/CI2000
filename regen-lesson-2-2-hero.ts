import * as fs from 'fs';
import * as path from 'path';
import { generateImage, isComfyUIAvailable } from '../../../../src/ai/media/image-providers.js';
import sharp from 'sharp';

const PROJECT_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/, '$1')));
const OUTPUT_DIR = path.join(PROJECT_DIR, 'media', 'images', 'heroes');

async function main() {
  const available = await isComfyUIAvailable();
  if (!available) {
    console.error('ComfyUI is not available at http://127.0.0.1:8188');
    process.exit(1);
  }
  console.log('ComfyUI is running');

  const prompt = 'Wide shot from behind and slightly above showing a stylized healthcare professional in scrubs seated at a clean modern desk, visible from mid-back up with full head clearly visible in frame. Two monitors in front: left monitor shows plain unformatted gray blocks stacked vertically, right monitor shows beautifully structured abstract layout with navy blue header blocks, teal accent lines, organized sections with warm gold highlights. Subtle glowing teal sparkle particles flow between the two screens suggesting transformation. Character is small in frame, centered in the lower third of the composition. Spacious modern healthcare office with white walls, warm overhead lighting. The desk and monitors dominate the scene with open ceiling space above. 3D rendered digital illustration, smooth clean surfaces, Pixar-quality stylized character with simplified features, modern architectural visualization, warm professional lighting, soft ambient occlusion. Navy and teal color palette with warm gold accents. No text, no words, no readable content.';

  const pngPath = path.join(OUTPUT_DIR, 'lesson-2-2-hero.png');
  console.log('Generating lesson-2-2-hero...');

  const result = await generateImage({
    prompt,
    width: 1280,
    height: 480,
    outputPath: pngPath,
    provider: 'comfyui',
  });

  if (result.success) {
    console.log('Generated PNG successfully');
    const jpgPath = path.join(OUTPUT_DIR, 'lesson-2-2-hero.jpg');
    await sharp(pngPath).jpeg({ quality: 85, mozjpeg: true }).toFile(jpgPath);
    const stats = fs.statSync(jpgPath);
    console.log('Converted to JPG: ' + (stats.size / 1024).toFixed(0) + ' KB');
    fs.unlinkSync(pngPath);
    console.log('Done! lesson-2-2-hero.jpg generated successfully.');
  } else {
    console.error('Failed: ' + result.error);
    process.exit(1);
  }
}

main().catch(err => {
  console.error('Error: ' + err.message);
  process.exit(1);
});
