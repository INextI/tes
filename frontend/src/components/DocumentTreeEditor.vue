<script setup lang="ts">
import draggable from 'vuedraggable'
import type { DocumentNode } from '@/types/formatting'
import { useFormatterStore } from '@/stores/formatterStore'

const store = useFormatterStore()

const props = defineProps<{
  nodes: DocumentNode[]
}>()

type NewNodeType = 'heading_1' | 'heading_2' | 'paragraph' | 'bullet_list' | 'number_list'

function createNode(type: NewNodeType): DocumentNode {
  if (type === 'paragraph') {
    return {
      id: crypto.randomUUID(),
      kind: 'block',
      title: 'Новый абзац',
      block: {
        id: Date.now(),
        type: 'paragraph',
        text: 'Новый абзац',
      },
      children: [],
    }
  }

    if (type === 'bullet_list' || type === 'number_list') {
    const listType = type === 'number_list' ? 'number' : 'bullet'

    return {
        id: crypto.randomUUID(),
        kind: 'group',
        title: listType === 'number' ? 'Нумерованный список' : 'Маркированный список',
        listType,
        children: [
        {
            id: crypto.randomUUID(),
            kind: 'block',
            title: 'Новый элемент списка',
            block: {
            id: Date.now(),
            type: 'list_item',
            text: 'Новый элемент списка',
            metadata: {
                list_type: listType,
            },
            },
            children: [],
        },
        ],
        collapsed: false,
    }
    }

  const levelMap = {
    heading_1: 1,
    heading_2: 2,
  }

  const level = levelMap[type]

  return {
    id: crypto.randomUUID(),
    kind: 'section',
    title: 'Новый раздел',
    block: {
      id: Date.now(),
      type: 'heading',
      text: 'Новый раздел',
      level,
    },
    children: [],
    collapsed: true,
  }
}

function addNodeAfter(nodes: DocumentNode[], index: number, type: NewNodeType) {
  nodes.splice(index + 1, 0, createNode(type))
}

function addChildNode(node: DocumentNode, type: NewNodeType) {
  node.children.push(createNode(type))
  node.collapsed = false
}

function deleteNode(nodes: DocumentNode[], index: number) {
  nodes.splice(index, 1)
}

function updateTitle(node: DocumentNode) {
  if (node.block) {
    node.block.text = node.title
  }
}

function getNodeKindLabel(node: DocumentNode) {
  if (node.kind === 'section') {
    const level = node.block?.level ?? 1

    if (level === 1) return 'Глава'
    if (level === 2) return 'Подглава'
    if (level === 3) return 'Пункт'

    return 'Раздел'
  }

  if (node.kind === 'group') {
    return node.title
  }

  if (node.block?.type === 'paragraph') return 'Абзац'
  if (node.block?.type === 'list_item') return 'Элемент списка'
  if (node.block?.type === 'table') return 'Таблица'
  if (node.block?.type === 'image') return 'Изображение'
  if (node.block?.type === 'reference') return 'Источник'
  if (node.block?.type === 'page_break') return 'Разрыв'

  return 'Блок'
}

function canEditTitle(node: DocumentNode) {
  if (node.kind === 'group') return false
  return true
}

function addListItem(node: DocumentNode) {
  const listType = node.listType ?? 'bullet'

  node.children.push({
    id: crypto.randomUUID(),
    kind: 'block',
    title: 'Новый элемент списка',
    block: {
      id: Date.now() + Math.floor(Math.random() * 1000),
      type: 'list_item',
      text: 'Новый элемент списка',
      metadata: {
        list_type: listType,
      },
    },
    children: [],
  })

  node.collapsed = false
}
</script>

<template>
  <draggable
    v-model="props.nodes"
    group="document-tree"
    item-key="id"
    handle=".drag-handle"
    animation="180"
  >
    <template #item="{ element, index }">
      <div class="tree-node">
        <div
          class="tree-node-header"
          :class="{ selected: store.selectedNodeId === element.id }"
          @click="store.setSelectedNodeId(element.id)"
        >
          <span class="drag-handle">☰</span>

          <button
            v-if="element.children.length"
            class="small-button"
            @click.stop="element.collapsed = !element.collapsed"
          >
            {{ element.collapsed ? '▶' : '▼' }}
          </button>

          <button
            v-if="element.kind === 'group' && element.listType"
            class="small-button"
            @click.stop="addListItem(element)"
          >
            + элемент
          </button>

          <span class="node-kind">
            {{ getNodeKindLabel(element) }}
          </span>

          <button
            v-if="canEditTitle(element)"
            class="node-title-button"
            @click.stop="store.setSelectedNodeId(element.id)"
          >
            {{ element.title }}
          </button>

          <span
            v-else
            class="node-title-static"
          >
            {{ element.title }}
          </span>

          <select
            class="small-select"
            @click.stop
            @change.stop="addNodeAfter(props.nodes, index, ($event.target as HTMLSelectElement).value as NewNodeType); ($event.target as HTMLSelectElement).value = ''"
          >
            <option value="">+ рядом</option>
            <option value="heading_1">Глава</option>
            <option value="heading_2">Подглава</option>
            <option value="paragraph">Абзац</option>
            <option value="bullet_list">Маркированный список</option>
            <option value="number_list">Нумерованный список</option>
          </select>

          <select
            v-if="element.kind === 'section' || element.kind === 'group'"
            class="small-select"
            @click.stop
            @change.stop="addChildNode(element, ($event.target as HTMLSelectElement).value as NewNodeType); ($event.target as HTMLSelectElement).value = ''"
          >
            <option value="">+ внутрь</option>
            <option value="heading_2">Подглава</option>
            <option value="paragraph">Абзац</option>
            <option value="bullet_list">Маркированный список</option>
            <option value="number_list">Нумерованный список</option>
          </select>

          <button
            class="small-button danger"
            @click.stop="deleteNode(props.nodes, index)"
          >
            удалить
          </button>
        </div>

        <div
          v-if="!element.collapsed && element.children.length"
          class="tree-children"
        >
          <DocumentTreeEditor :nodes="element.children" />
        </div>
      </div>
    </template>
  </draggable>
</template>