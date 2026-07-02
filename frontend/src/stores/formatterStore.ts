import { defineStore } from 'pinia'
import type {
  FormattingOptions,
  StyleConfig,
  ParsedDocument,
  DocumentBlock,
  DocumentNode,
} from '@/types/formatting'

import {
  buildDocumentTree,
  flattenDocumentTree,
} from '@/utils/documentTree'

export const useFormatterStore = defineStore('formatter', {
  state: () => ({
    documentId: null as string | null,
    file: null as File | null,
    parsedDocument: null as ParsedDocument | null,
    documentTree: [] as DocumentNode[],
    selectedNodeId: null as string | null,

    options: {
      add_page_numbers: true,
      page_numbers_start_page: 2,
      page_number_start_value: 1,
      add_table_of_contents: true,
    } as FormattingOptions,

    styleConfig: {
      page: {
        top_margin_cm: 2,
        bottom_margin_cm: 2,
        left_margin_cm: 3,
        right_margin_cm: 1.5,
      },
      normal: {
        font_name: 'Times New Roman',
        font_size: 14,
        bold: false,
        italic: false,
        alignment: 'justify',
        first_line_indent_cm: 1.25,
        line_spacing: 1.5,
        space_before_pt: 0,
        space_after_pt: 0,
      },
      heading_1: {
        font_name: 'Times New Roman',
        font_size: 14,
        bold: true,
        italic: false,
        alignment: 'center',
        first_line_indent_cm: 0,
        line_spacing: 1.5,
        space_before_pt: 12,
        space_after_pt: 6,
      },
      heading_2: {
        font_name: 'Times New Roman',
        font_size: 14,
        bold: true,
        italic: false,
        alignment: 'left',
        first_line_indent_cm: 0,
        line_spacing: 1.5,
        space_before_pt: 12,
        space_after_pt: 6,
      },
      heading_3: {
        font_name: 'Times New Roman',
        font_size: 14,
        bold: true,
        italic: false,
        alignment: 'left',
        first_line_indent_cm: 0,
        line_spacing: 1.5,
        space_before_pt: 12,
        space_after_pt: 6,
      },
      caption: {
        font_name: 'Times New Roman',
        font_size: 14,
        bold: false,
        italic: false,
        alignment: 'center',
        first_line_indent_cm: 0,
        line_spacing: 1.5,
        space_before_pt: 0,
        space_after_pt: 0,
      },
      reference: {
        font_name: 'Times New Roman',
        font_size: 14,
        bold: false,
        italic: false,
        alignment: 'justify',
        first_line_indent_cm: 1.25,
        line_spacing: 1.5,
        space_before_pt: 0,
        space_after_pt: 0,
      },
      list_item: {
        font_name: 'Times New Roman',
        font_size: 14,
        bold: false,
        italic: false,
        alignment: 'justify',
        first_line_indent_cm: 1.25,
        line_spacing: 1.5,
        space_before_pt: 0,
        space_after_pt: 0,
      },
    } as StyleConfig,
  }),

  actions: {
    setParsedDocument(parsed: ParsedDocument | null) {
      this.parsedDocument = parsed
      this.documentId = parsed?.document_id ?? null
      this.documentTree = parsed ? buildDocumentTree(parsed.blocks) : []
    },
    setDocumentFromTemplate(parsed: ParsedDocument) {
      this.file = null
      this.setParsedDocument(parsed)
    },
    syncBlocksFromTree() {
      if (this.parsedDocument) {
        this.parsedDocument.blocks = flattenDocumentTree(this.documentTree)
      }
    },
    setSelectedNodeId(id: string | null) {
      this.selectedNodeId = id
    },
    closeNodeEditor() {
      this.selectedNodeId = null
    },
    setFile(file: File | null) {
      this.file = file
    },
  },
})