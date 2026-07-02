<script setup lang="ts">
import { ref } from 'vue'
import { useFormatterStore } from '@/stores/formatterStore'
import { parseDocx } from '@/api/formatterApi'
import DocumentTreeEditor from '@/components/DocumentTreeEditor.vue'
import type { DocumentNode } from '@/types/formatting'
import NodeEditor from '@/components/NodeEditor.vue'

type NewNodeType = 'heading_1' | 'heading_2' | 'paragraph' | 'list'

const store = useFormatterStore()

const isLoading = ref(false)
const errorMessage = ref('')

function createRootNode(type: NewNodeType): DocumentNode {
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

  if (type === 'list') {
    return {
      id: crypto.randomUUID(),
      kind: 'group',
      title: 'Список',
      listType: 'number',
      children: [
        {
          id: crypto.randomUUID(),
          kind: 'block',
          title: 'Новый элемент списка',
          block: {
            id: Date.now(),
            type: 'list_item',
            text: 'Новый элемент списка',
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

function addRootNode(event: Event) {
  const select = event.target as HTMLSelectElement
  const value = select.value as NewNodeType

  if (!value) return

  store.documentTree.push(createRootNode(value))
  select.value = ''
}

async function parseStructure() {
  if (!store.file) {
    errorMessage.value = 'Сначала выберите DOCX-файл'
    return
  }

  isLoading.value = true
  errorMessage.value = ''

  try {
    const parsed = await parseDocx(store.file)
    store.setParsedDocument(parsed)
  } catch (error) {
    errorMessage.value =
      error instanceof Error ? error.message : 'Неизвестная ошибка'
  } finally {
    isLoading.value = false
  }
}

function syncTree() {
  store.syncBlocksFromTree()
}
</script>

<template>
  <section class="card">
    <h2>3. Редактор структуры документа</h2>

    <button
      :disabled="isLoading || !store.file"
      @click="parseStructure"
    >
      {{ isLoading ? 'Распознавание...' : 'Распознать структуру' }}
    </button>

    <p v-if="errorMessage" class="error">
      {{ errorMessage }}
    </p>

    <div v-if="store.documentTree.length" class="structure">
      <p class="hint">
        Разделы и подразделы можно раскрывать, редактировать, удалять и переставлять.
      </p>

      <div class="tree-toolbar">
        <select class="small-select" @change="addRootNode">
          <option value="">+ добавить в конец документа</option>
          <option value="heading_1">Глава</option>
          <option value="heading_2">Подглава</option>
          <option value="paragraph">Абзац</option>
          <option value="list">Список</option>
        </select>
      </div>

        <DocumentTreeEditor :nodes="store.documentTree" />
        <NodeEditor />

      <button class="secondary-button" @click="syncTree">
        Применить изменения структуры
      </button>
    </div>
  </section>
</template>