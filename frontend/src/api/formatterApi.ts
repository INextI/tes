import type {
  FormattingOptions,
  StyleConfig,
  ParsedDocument,
} from '@/types/formatting'

const API_BASE_URL = '/api'

function buildOptionsParams(options: FormattingOptions) {
  return new URLSearchParams({
    add_page_numbers: String(options.add_page_numbers),
    page_numbers_start_page: String(options.page_numbers_start_page),
    page_number_start_value: String(options.page_number_start_value),
    add_table_of_contents: String(options.add_table_of_contents),
  })
}

export async function formatDocxWithCustomStyle(
  file: File,
  styleConfig: StyleConfig,
  options: FormattingOptions,
): Promise<Blob> {
  const formData = new FormData()

  formData.append('file', file)
  formData.append('style_config_json', JSON.stringify(styleConfig))

  const params = buildOptionsParams(options)

  const response = await fetch(
    `${API_BASE_URL}/documents/format/docx/custom-style?${params.toString()}`,
    {
      method: 'POST',
      body: formData,
    },
  )

  if (!response.ok) {
    const errorText = await response.text()
    console.error('formatDocxWithCustomStyle error:', errorText)
    throw new Error('Ошибка форматирования документа')
  }

  return response.blob()
}

export async function parseDocx(file: File): Promise<ParsedDocument> {
  const formData = new FormData()
  formData.append('file', file)

  const response = await fetch(`${API_BASE_URL}/documents/parse/docx`, {
    method: 'POST',
    body: formData,
  })

  if (!response.ok) {
    const errorText = await response.text()
    console.error('parseDocx error:', errorText)
    throw new Error('Ошибка распознавания структуры документа')
  }

  return response.json()
}

export async function formatParsedBlocksWithCustomStyle(
  parsedDocument: ParsedDocument,
  styleConfig: StyleConfig,
  options: FormattingOptions,
): Promise<Blob> {
  const params = buildOptionsParams(options)

  const response = await fetch(
    `${API_BASE_URL}/documents/format/blocks/custom-style?${params.toString()}`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        title: parsedDocument.title,
        author: parsedDocument.author,
        blocks: parsedDocument.blocks,
        style_config: styleConfig,
      }),
    },
  )

  if (!response.ok) {
    const errorText = await response.text()
    console.error('formatParsedBlocks error:', errorText)
    throw new Error('Ошибка форматирования измененной структуры')
  }

  return response.blob()
}

export async function rebuildDocument(
  documentId: string,
  parsedDocument: ParsedDocument,
  styleConfig: StyleConfig,
  options: FormattingOptions,
): Promise<Blob> {
  const params = buildOptionsParams(options)

  const response = await fetch(
    `${API_BASE_URL}/documents/rebuild?${params.toString()}`,
    {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        document_id: documentId,
        blocks: parsedDocument.blocks,
        style_config: styleConfig,
      }),
    },
  )

  if (!response.ok) {
    const errorText = await response.text()
    console.error('rebuildDocument error:', errorText)
    throw new Error('Ошибка сборки измененного документа')
  }

  return response.blob()
}