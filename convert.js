#!/usr/bin/env node
/**
 * Interactive TipTap Converter
 * Easy-to-use wrapper for convert_to_tiptap.js
 */

import { readFileSync } from 'fs';
import { execSync } from 'child_process';
import { globSync } from 'glob';
import * as readline from 'readline';

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

function question(prompt) {
    return new Promise((resolve) => {
        rl.question(prompt, resolve);
    });
}

function printBanner() {
    console.log('='.repeat(60));
    console.log('  📝 Markdown → TipTap Converter - Interactive Mode');
    console.log('='.repeat(60));
    console.log();
}

function findMdFiles() {
    const files = globSync('output/md/batch_*.json');
    return files.sort();
}

async function selectMode() {
    console.log('🔧 Conversion Mode:');
    console.log('  1. Convert single file');
    console.log('  2. Convert all files');
    console.log('  3. Convert range (e.g., batch 1-10)');
    console.log();

    const mode = await question('Select mode (1-3): ');
    return mode.trim();
}

async function selectSingleFile(files) {
    console.log('\n📚 Available files:');
    files.forEach((file, i) => {
        console.log(`  ${i + 1}. ${file}`);
    });

    const choice = await question(`\nSelect file (1-${files.length}): `);
    const idx = parseInt(choice) - 1;

    if (idx >= 0 && idx < files.length) {
        return [files[idx]];
    }

    console.log('Invalid selection');
    return [];
}

async function selectRange(files) {
    console.log(`\n📦 Found ${files.length} files`);
    console.log('Enter range (e.g., "1-10" or "5-15")');

    const range = await question('Range: ');
    const match = range.match(/(\d+)-(\d+)/);

    if (!match) {
        console.log('Invalid format. Use format like: 1-10');
        return [];
    }

    const start = parseInt(match[1]) - 1;
    const end = parseInt(match[2]);

    return files.slice(start, end);
}

async function convertFiles(files) {
    console.log(`\n🚀 Converting ${files.length} file(s)...`);
    console.log();

    let success = 0;
    let failed = 0;

    for (let i = 0; i < files.length; i++) {
        const file = files[i];
        const filename = file.split('/').pop();

        process.stdout.write(`[${i + 1}/${files.length}] ${filename}... `);

        try {
            execSync(`node convert_to_tiptap.js "${file}"`, {
                stdio: 'pipe',
                timeout: 30000
            });
            console.log('✅');
            success++;
        } catch (error) {
            console.log('❌');
            failed++;
        }
    }

    console.log();
    console.log('='.repeat(60));
    console.log(`✅ Converted: ${success}/${files.length}`);
    if (failed > 0) {
        console.log(`❌ Failed: ${failed}`);
    }
    console.log();
    console.log('📁 Output: output/tiptap/');
}

async function main() {
    printBanner();

    const mdFiles = findMdFiles();

    if (mdFiles.length === 0) {
        console.log('❌ No markdown JSON files found in output/md/');
        console.log('💡 Run digitizer first to generate MD files');
        rl.close();
        return;
    }

    console.log(`📦 Found ${mdFiles.length} markdown files\n`);

    const mode = await selectMode();
    let filesToConvert = [];

    switch (mode) {
        case '1':
            filesToConvert = await selectSingleFile(mdFiles);
            break;
        case '2':
            const confirmAll = await question(`Convert all ${mdFiles.length} files? (y/n): `);
            if (confirmAll.toLowerCase() === 'y') {
                filesToConvert = mdFiles;
            }
            break;
        case '3':
            filesToConvert = await selectRange(mdFiles);
            break;
        default:
            console.log('Invalid mode');
            rl.close();
            return;
    }

    if (filesToConvert.length === 0) {
        console.log('❌ No files selected');
        rl.close();
        return;
    }

    await convertFiles(filesToConvert);

    rl.close();
    console.log('🎉 Done!');
}

main().catch(console.error);
