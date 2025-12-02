#!/usr/bin/env node
/**
 * Quick Converter - Simple shorthand commands
 */

import { execSync } from 'child_process';
import { globSync } from 'glob';

const args = process.argv.slice(2);

function printHelp() {
    console.log(`
📝 TipTap Converter - Quick Commands

Usage:
  node convert.js <command> [options]

Commands:
  all              Convert all MD files
  single <num>     Convert single batch (e.g., "single 3" for batch_1_3.json)
  range <start> <end>  Convert range (e.g., "range 1 10")
  file <path>      Convert specific file
  latest           Convert latest batch file
  help             Show this help

Examples:
  node convert.js all
  node convert.js single 3
  node convert.js range 1 10
  node convert.js latest
  node convert.js file output/md/batch_1_3.json

Aliases:
  a     → all
  s     → single
  r     → range
  l     → latest
`);
}

function findMdFiles() {
    return globSync('output/md/batch_*.json').sort();
}

function convertFile(file) {
    try {
        execSync(`node convert_to_tiptap.js "${file}"`, { stdio: 'inherit' });
        return true;
    } catch {
        return false;
    }
}

function convertAll() {
    const files = findMdFiles();
    if (files.length === 0) {
        console.log('❌ No MD files found');
        return;
    }

    console.log(`🔄 Converting ${files.length} files...\n`);

    let success = 0;
    files.forEach((file, i) => {
        const name = file.split('/').pop();
        process.stdout.write(`[${i + 1}/${files.length}] ${name}... `);
        if (convertFile(file)) {
            console.log('✅');
            success++;
        } else {
            console.log('❌');
        }
    });

    console.log(`\n✅ ${success}/${files.length} converted successfully`);
}

function convertSingle(batchNum) {
    const files = findMdFiles();
    const file = files.find(f => f.includes(`batch_`) && f.includes(`_${batchNum}.json`));

    if (!file) {
        console.log(`❌ Batch ${batchNum} not found`);
        return;
    }

    console.log(`🔄 Converting ${file}...`);
    if (convertFile(file)) {
        console.log('✅ Done');
    }
}

function convertRange(start, end) {
    const files = findMdFiles();
    const filtered = files.filter((f, i) => i >= start - 1 && i < end);

    if (filtered.length === 0) {
        console.log('❌ No files in range');
        return;
    }

    console.log(`🔄 Converting ${filtered.length} files...\n`);

    let success = 0;
    filtered.forEach((file, i) => {
        const name = file.split('/').pop();
        process.stdout.write(`[${i + 1}/${filtered.length}] ${name}... `);
        if (convertFile(file)) {
            console.log('✅');
            success++;
        } else {
            console.log('❌');
        }
    });

    console.log(`\n✅ ${success}/${filtered.length} converted`);
}

function convertLatest() {
    const files = findMdFiles();
    if (files.length === 0) {
        console.log('❌ No MD files found');
        return;
    }

    const latest = files[files.length - 1];
    console.log(`🔄 Converting ${latest}...`);
    if (convertFile(latest)) {
        console.log('✅ Done');
    }
}

// Main
const command = args[0];

switch (command) {
    case 'all':
    case 'a':
        convertAll();
        break;

    case 'single':
    case 's':
        if (!args[1]) {
            console.log('❌ Batch number required. Example: node convert.js single 3');
        } else {
            convertSingle(args[1]);
        }
        break;

    case 'range':
    case 'r':
        if (!args[1] || !args[2]) {
            console.log('❌ Start and end required. Example: node convert.js range 1 10');
        } else {
            convertRange(parseInt(args[1]), parseInt(args[2]));
        }
        break;

    case 'file':
        if (!args[1]) {
            console.log('❌ File path required');
        } else {
            convertFile(args[1]);
        }
        break;

    case 'latest':
    case 'l':
        convertLatest();
        break;

    case 'help':
    case '-h':
    case '--help':
    default:
        printHelp();
}
