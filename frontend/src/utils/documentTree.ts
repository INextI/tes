import type { DocumentBlock, DocumentNode } from '@/types/formatting'

function nodeId(prefix: string, index: number) {
  return `${prefix}-${index}-${crypto.randomUUID()}`
}

export function buildDocumentTree(blocks: DocumentBlock[]): DocumentNode[] {
  const root: DocumentNode[] = []
  const stack: DocumentNode[] = []

  let currentListGroup: DocumentNode | null = null

  blocks.forEach((block, index) => {
    if (block.type === 'heading') {
      currentListGroup = null

      const level = block.level ?? 1

      const section: DocumentNode = {
        id: nodeId('section', index),
        kind: 'section',
        title: block.text || 'Без названия',
        block,
        children: [],
        collapsed: true,
      }

      while (stack.length && ((stack[stack.length - 1].block?.level ?? 1) >= level)) {
        stack.pop()
      }

      if (stack.length === 0) {
        root.push(section)
      } else {
        stack[stack.length - 1].children.push(section)
      }

      stack.push(section)
      return
    }

    if (block.type === 'list_item') {
      const parent = stack[stack.length - 1]
      const target = parent ? parent.children : root

      if (!currentListGroup || !target.includes(currentListGroup)) {
        currentListGroup = {
          id: nodeId('list', index),
          kind: 'group',
          title: 'Список',
          children: [],
          collapsed: true,
        }
        target.push(currentListGroup)
      }

      currentListGroup.children.push({
        id: nodeId('block', index),
        kind: 'block',
        title: block.text || 'Элемент списка',
        block,
        children: [],
      })

      return
    }

    currentListGroup = null

    const blockNode: DocumentNode = {
      id: nodeId('block', index),
      kind: 'block',
      title: getBlockTitle(block),
      block,
      children: [],
    }

    const parent = stack[stack.length - 1]
    if (parent) {
      parent.children.push(blockNode)
    } else {
      root.push(blockNode)
    }
  })

  return root
}

export function flattenDocumentTree(nodes: DocumentNode[]): DocumentBlock[] {
  const result: DocumentBlock[] = []

  function walk(nodeList: DocumentNode[], parentListType?: 'bullet' | 'number') {
    for (const node of nodeList) {
      const currentListType = node.listType ?? parentListType

      if (node.block) {
        const block = { ...node.block }

        if (block.type === 'list_item') {
          block.metadata = {
            ...(block.metadata ?? {}),
            list_type: currentListType ?? 'bullet',
          }
        }

        result.push(block)
      }

      if (node.children.length) {
        walk(node.children, currentListType)
      }
    }
  }

  walk(nodes)

  return result
}

export function getBlockTitle(block: DocumentBlock) {
  if (block.text) return block.text

  const labels: Record<string, string> = {
    table: 'Таблица',
    image: 'Изображение',
    formula: 'Формула',
    page_break: 'Разрыв страницы',
    figure_caption: 'Подпись рисунка',
    table_caption: 'Подпись таблицы',
    reference: 'Источник',
  }

  return labels[block.type] ?? block.type
}