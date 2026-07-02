export interface PageStyle {
  top_margin_cm: number
  bottom_margin_cm: number
  left_margin_cm: number
  right_margin_cm: number
}

export interface TextStyle {
  font_name: string
  font_size: number
  bold: boolean
  italic: boolean
  alignment: 'left' | 'center' | 'right' | 'justify'
  first_line_indent_cm: number
  line_spacing: number
  space_before_pt: number
  space_after_pt: number
}

export interface FormattingOptions {
  add_page_numbers: boolean
  page_numbers_start_page: number
  page_number_start_value: number
  add_table_of_contents: boolean
}

export interface StyleConfig {
  page: PageStyle
  normal: TextStyle
  heading_1: TextStyle
  heading_2: TextStyle
  heading_3: TextStyle
  caption: TextStyle
  reference: TextStyle
  list_item: TextStyle
}

export interface DocumentBlock {
  id?: number
  type: string
  text?: string
  level?: number
  metadata?: Record<string, unknown>
  rows?: unknown[]
}

export interface ParsedDocument {
  document_id?: string
  title?: string
  author?: string
  blocks: DocumentBlock[]
}

export interface DocumentNode {
  id: string
  kind: 'section' | 'group' | 'block'
  title: string
  block?: DocumentBlock
  children: DocumentNode[]
  collapsed?: boolean
  listType?: 'bullet' | 'number'
}