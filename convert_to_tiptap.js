import { readFileSync, writeFileSync, mkdirSync } from 'fs';
import { join, dirname } from 'path';
import { JSDOM } from 'jsdom';
import { generateJSON, Node, mergeAttributes } from '@tiptap/core';
import StarterKit from '@tiptap/starter-kit';
import Image from '@tiptap/extension-image';
import Link from '@tiptap/extension-link';
import Underline from '@tiptap/extension-underline';
import TextAlign from '@tiptap/extension-text-align';
import Superscript from '@tiptap/extension-superscript';
import Subscript from '@tiptap/extension-subscript';
import Highlight from '@tiptap/extension-highlight';
import Placeholder from '@tiptap/extension-placeholder';
import { Table } from '@tiptap/extension-table';
import { TableRow } from '@tiptap/extension-table-row';
import { TableHeader } from '@tiptap/extension-table-header';
import { TableCell } from '@tiptap/extension-table-cell';
import MarkdownIt from 'markdown-it';

// Setup JSDOM for Node.js environment
const dom = new JSDOM();
global.window = dom.window;
global.document = dom.window.document;

// Initialize markdown-it with math support
const md = new MarkdownIt({
  html: true,
  linkify: true,
  typographer: true
});

// Custom TipTap extension: MoleculeDiagram
// Node.js-compatible version for parsing/rendering (no React component)
const MoleculeDiagram = Node.create({
  name: 'moleculeDiagram',

  group: 'block',

  atom: true,

  addAttributes() {
    return {
      smiles: {
        default: '',
      },
      caption: {
        default: '',
      },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'div[data-type="molecule-diagram"]',
        getAttrs: (node) => ({
          smiles: node.getAttribute('data-smiles') || '',
          caption: node.getAttribute('data-caption') || '',
        }),
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    return [
      'div',
      mergeAttributes(
        {
          'data-type': 'molecule-diagram',
          'data-smiles': HTMLAttributes.smiles || '',
          'data-caption': HTMLAttributes.caption || '',
          class: 'molecule-diagram-placeholder',
        }
      ),
      `Molecule: ${HTMLAttributes.smiles || 'N/A'}${HTMLAttributes.caption ? ` (${HTMLAttributes.caption})` : ''}`,
    ];
  },
});

// Custom TipTap extension: ReactionDiagram
// Node.js-compatible version for parsing/rendering (no React component)
const ReactionDiagram = Node.create({
  name: 'reactionDiagram',

  group: 'block',

  atom: true,

  addAttributes() {
    return {
      reactionSmiles: {
        default: '',
      },
      reagents: {
        default: '',
      },
      conditions: {
        default: '',
      },
      yieldText: {
        default: '',
      },
    };
  },

  parseHTML() {
    return [
      {
        tag: 'div[data-type="reaction-diagram"]',
        getAttrs: (node) => ({
          reactionSmiles: node.getAttribute('data-reaction-smiles') || '',
          reagents: node.getAttribute('data-reagents') || '',
          conditions: node.getAttribute('data-conditions') || '',
          yieldText: node.getAttribute('data-yield') || '',
        }),
      },
    ];
  },

  renderHTML({ HTMLAttributes }) {
    return [
      'div',
      mergeAttributes(
        {
          'data-type': 'reaction-diagram',
          'data-reaction-smiles': HTMLAttributes.reactionSmiles || '',
          'data-reagents': HTMLAttributes.reagents || '',
          'data-conditions': HTMLAttributes.conditions || '',
          'data-yield': HTMLAttributes.yieldText || '',
          class: 'reaction-diagram-placeholder',
        }
      ),
      `Reaction: ${HTMLAttributes.reactionSmiles || 'N/A'}${HTMLAttributes.reagents ? ` | Reagents: ${HTMLAttributes.reagents}` : ''}${HTMLAttributes.conditions ? ` | Conditions: ${HTMLAttributes.conditions}` : ''}${HTMLAttributes.yieldText ? ` | Yield: ${HTMLAttributes.yieldText}` : ''}`,
    ];
  },
});


// TipTap extensions - matching your editor configuration
const extensions = [
  StarterKit.configure({
    heading: {
      levels: [1, 2, 3, 4, 5, 6]
    }
  }),
  Image.configure({
    inline: false,
    allowBase64: true
  }),
  Link.configure({
    openOnClick: false,
    HTMLAttributes: {
      class: 'editor-link',
    },
  }),
  Underline,
  TextAlign.configure({
    types: ['heading', 'paragraph'],
    alignments: ['left', 'center', 'right', 'justify'],
  }),
  Superscript,
  Subscript,
  Highlight.configure({
    multicolor: true,
  }),
  Placeholder.configure({
    placeholder: 'Write something...',
  }),
  Table.configure({
    resizable: true,
    HTMLAttributes: {
      class: 'tiptap-table',
    },
  }),
  TableRow,
  TableHeader,
  TableCell,
  // Custom chemistry extensions
  MoleculeDiagram,
  ReactionDiagram
];

/**
 * Convert markdown to TipTap JSON
 * Math expressions ($...$) and ($$...$$) are kept as plain text for frontend rendering
 */
function markdownToTiptap(markdown) {
  if (!markdown || markdown.trim() === '') {
    return {
      type: 'doc',
      content: []
    };
  }

  try {
    // Convert markdown to HTML using markdown-it
    // Math delimiters ($...$, $$...$$) will pass through as plain text
    const html = md.render(markdown);

    // Generate TipTap JSON from HTML
    const json = generateJSON(html, extensions);

    return json;
  } catch (error) {
    console.error('Error converting markdown:', error);
    return {
      type: 'doc',
      content: [{
        type: 'paragraph',
        content: [{
          type: 'text',
          text: markdown
        }]
      }]
    };
  }
}

/**
 * Process a single batch JSON file
 */
function processBatchFile(inputFile, outputFile) {
  console.log(`\n📄 Processing: ${inputFile}`);

  try {
    // Read input JSON
    const rawData = readFileSync(inputFile, 'utf-8');
    const batchData = JSON.parse(rawData);

    if (!Array.isArray(batchData)) {
      throw new Error('Expected an array of questions');
    }

    // Convert each question
    const convertedBatch = batchData.map((item, index) => {
      console.log(`  ✓ Converting question ${index + 1}/${batchData.length}`);

      return {
        question: markdownToTiptap(item.question),
        answer: markdownToTiptap(item.answer),
        metadata: item.metadata
      };
    });

    // Create output directory if it doesn't exist
    const outputDir = dirname(outputFile);
    mkdirSync(outputDir, { recursive: true });

    // Write output
    writeFileSync(outputFile, JSON.stringify(convertedBatch, null, 2), 'utf-8');
    console.log(`✅ Saved: ${outputFile}`);
    console.log(`   Converted ${convertedBatch.length} questions\n`);

    return convertedBatch.length;

  } catch (error) {
    console.error(`❌ Error processing ${inputFile}:`, error.message);
    return 0;
  }
}

/**
 * Main execution
 */
function main() {
  const args = process.argv.slice(2);

  if (args.length === 0) {
    console.log('\n📋 Usage:');
    console.log('  node convert_to_tiptap.js <input.json> [output.json]');
    console.log('\nExample:');
    console.log('  node convert_to_tiptap.js output/md/batch_1_3.json');
    console.log('  node convert_to_tiptap.js output/md/batch_1_3.json output/tiptap/batch_1_3_tiptap.json');
    console.log('\nIf output file is not specified, it will be saved to output/tiptap/ directory.\n');
    process.exit(1);
  }

  const inputFile = args[0];
  let outputFile = args[1];

  // Generate output filename if not provided
  if (!outputFile) {
    // Extract just the filename from the input path
    const inputFilename = inputFile.split(/[\\/]/).pop();
    const parts = inputFilename.split('.');
    const ext = parts.pop();
    const base = parts.join('.');

    // Save to output/tiptap/ directory
    outputFile = join('output', 'tiptap', `${base}_tiptap.${ext}`);
  }

  console.log('\n🚀 Markdown to TipTap JSON Converter');
  console.log('=====================================');

  const count = processBatchFile(inputFile, outputFile);

  if (count > 0) {
    console.log(`\n✨ Conversion complete! Processed ${count} questions.`);
  } else {
    console.log('\n⚠️  No questions were converted.');
    process.exit(1);
  }
}

main();
