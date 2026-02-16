#!/usr/bin/env node
/**
 * CI2000 Hero Image Generator
 *
 * Generates all 20 hero/banner images for CI2000 using ComfyUI Z-Image.
 * All prompts are TEXT-FREE to prevent garbled text in generated images.
 *
 * Usage:
 *   npx tsx clients/z-custom/UMA/CI2000/generate-hero-images.ts
 *   npx tsx clients/z-custom/UMA/CI2000/generate-hero-images.ts --resume  (skip existing)
 *   npx tsx clients/z-custom/UMA/CI2000/generate-hero-images.ts --only unit-1-header
 */

import * as fs from 'fs';
import * as path from 'path';
import { generateImage, isComfyUIAvailable } from '../../../../src/ai/media/image-providers.js';

const PROJECT_DIR = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Z]:)/, '$1')));
const PROMPTS_FILE = path.join(PROJECT_DIR, 'image-prompts-clean.json');
const OUTPUT_DIR = path.join(PROJECT_DIR, 'media', 'images', 'heroes');

const c = {
  reset: '\x1b[0m',
  bright: '\x1b[1m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
  cyan: '\x1b[36m',
};

interface PromptEntry {
  id: string;
  filename: string;
  type: string;
  prompt: string;
}

async function main() {
  const args = process.argv.slice(2);
  const resume = args.includes('--resume');
  const onlyIndex = args.indexOf('--only');
  const onlyId = onlyIndex >= 0 ? args[onlyIndex + 1] : null;

  console.log(`${c.cyan}${'='.repeat(70)}${c.reset}`);
  console.log(`${c.bright}CI2000 Hero Image Generator${c.reset}`);
  console.log(`${c.cyan}${'='.repeat(70)}${c.reset}`);

  // Check ComfyUI
  const available = await isComfyUIAvailable();
  if (!available) {
    console.error(`${c.red}ComfyUI is not available at http://127.0.0.1:8188${c.reset}`);
    console.error(`${c.red}Please start ComfyUI first.${c.reset}`);
    process.exit(1);
  }
  console.log(`${c.green}✓ ComfyUI is running${c.reset}\n`);

  // Load prompts
  const data = JSON.parse(fs.readFileSync(PROMPTS_FILE, 'utf-8'));
  let prompts: PromptEntry[] = data.prompts;

  // Filter if --only specified
  if (onlyId) {
    prompts = prompts.filter(p => p.id === onlyId);
    if (prompts.length === 0) {
      console.error(`${c.red}No prompt found with id: ${onlyId}${c.reset}`);
      process.exit(1);
    }
  }

  // Ensure output directory
  if (!fs.existsSync(OUTPUT_DIR)) {
    fs.mkdirSync(OUTPUT_DIR, { recursive: true });
    console.log(`${c.cyan}Created: ${OUTPUT_DIR}${c.reset}`);
  }

  let generated = 0;
  let skipped = 0;
  let failed = 0;

  for (let i = 0; i < prompts.length; i++) {
    const entry = prompts[i];
    const outputPath = path.join(OUTPUT_DIR, entry.filename);

    console.log(`\n${c.cyan}[${i + 1}/${prompts.length}] ${entry.id}${c.reset}`);

    // Skip existing if --resume
    if (resume && fs.existsSync(outputPath)) {
      console.log(`${c.yellow}  ⏭ Already exists, skipping${c.reset}`);
      skipped++;
      continue;
    }

    console.log(`${c.blue}  Generating: ${entry.filename}${c.reset}`);
    console.log(`${c.blue}  Prompt: ${entry.prompt.substring(0, 80)}...${c.reset}`);

    const result = await generateImage({
      prompt: entry.prompt,
      width: data.width || 1920,
      height: data.height || 1080,
      outputPath,
      provider: 'comfyui',
    });

    if (result.success) {
      const stats = fs.statSync(outputPath);
      const sizeMB = (stats.size / 1024 / 1024).toFixed(1);
      console.log(`${c.green}  ✓ Generated: ${entry.filename} (${sizeMB} MB)${c.reset}`);
      generated++;
    } else {
      console.log(`${c.red}  ✗ Failed: ${result.error}${c.reset}`);
      failed++;
    }

    // Brief pause between generations to let VRAM settle
    if (i < prompts.length - 1) {
      await new Promise(resolve => setTimeout(resolve, 2000));
    }
  }

  // Summary
  console.log(`\n${c.cyan}${'='.repeat(70)}${c.reset}`);
  console.log(`${c.bright}GENERATION COMPLETE${c.reset}`);
  console.log(`${c.cyan}${'='.repeat(70)}${c.reset}`);
  console.log(`${c.green}  Generated: ${generated}${c.reset}`);
  if (skipped > 0) console.log(`${c.yellow}  Skipped:   ${skipped}${c.reset}`);
  if (failed > 0) console.log(`${c.red}  Failed:    ${failed}${c.reset}`);
  console.log(`${c.cyan}  Output:    ${OUTPUT_DIR}${c.reset}`);

  process.exit(failed > 0 ? 1 : 0);
}

main().catch(err => {
  console.error(`${c.red}Fatal error: ${err.message}${c.reset}`);
  process.exit(1);
});
