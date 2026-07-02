<script setup lang="ts">
import { computed } from 'vue'
import { useFormatterStore } from '@/stores/formatterStore'
import { findNodeById } from '@/utils/treeSearch'

const store = useFormatterStore()

type EditableNodeType =
  | 'heading_1'
  | 'heading_2'
  | 'paragraph'
  | 'list_item'
  | 'reference'
  | 'figure_caption'
  | 'table_caption'

const selectedType = computed({
  get() {
    const node = selectedNode.value

    if (!node?.block) return 'paragraph'

    if (node.block.type === 'heading') {
      return node.block.level === 2 ? 'heading_2' : 'heading_1'
    }

    return node.block.type
  },

  set(value: EditableNodeType) {
    const node = selectedNode.value

    if (!node?.block) return

    if (value === 'heading_1') {
      node.kind = 'section'
      node.block.type = 'heading'
      node.block.level = 1
    } else if (value === 'heading_2') {
      node.kind = 'section'
      node.block.type = 'heading'
      node.block.level = 2
    } else {
      node.kind = 'block'
      node.block.type = value
      node.block.level = undefined
    }

    node.block.text = node.title
    node.block.metadata = {
      ...(node.block.metadata ?? {}),
      manually_changed_type: true,
    }
  },
})

const selectedNode = computed(() =>
  findNodeById(store.documentTree, store.selectedNodeId),
)

function close() {
  store.closeNodeEditor()
}

function updateText() {
  const node = selectedNode.value
  if (!node?.block) return
  node.block.text = node.title
}

function getTypeLabel(type?: string) {
  const node = selectedNode.value

  if (type === 'heading') {
    return node?.block?.level === 2 ? 'Подглава' : 'Глава'
  }

  const labels: Record<string, string> = {
    paragraph: 'Абзац',
    list_item: 'Элемент списка',
    reference: 'Источник',
    figure_caption: 'Подпись рисунка',
    table_caption: 'Подпись таблицы',
    page_break: 'Разрыв страницы',
    table: 'Таблица',
    image: 'Изображение',
  }

  return type ? labels[type] ?? type : 'Группа'
}
</script>

<template>
  <Teleport to="body">
    <div
      v-if="selectedNode"
      class="modal-overlay"
      @click.self="close"
    >
      <div class="modal-card">
        <div class="modal-header">
          <h3>Редактирование элемента</h3>

          <button
            class="modal-close"
            @click="close"
          >
            ×
          </button>
        </div>

        <p class="editor-meta">
          Тип: <strong>{{ getTypeLabel(selectedNode.block?.type) }}</strong>
        </p>

        <label v-if="selectedNode.block">
        Тип элемента
        <select v-model="selectedType">
            <option value="heading_1">Глава</option>
            <option value="heading_2">Подглава</option>
            <option value="paragraph">Абзац</option>
            <option value="list_item">Элемент списка</option>
            <option value="reference">Источник</option>
            <option value="figure_caption">Подпись рисунка</option>
            <option value="table_caption">Подпись таблицы</option>
        </select>
        </label>

        <template v-if="selectedNode.kind === 'group'">
          <p class="hint">
            Это группа элементов. Для редактирования выберите элемент внутри группы.
          </p>
        </template>

        <template v-else>
          <label>
            Текст
            <textarea
              v-model="selectedNode.title"
              rows="10"
              @input="updateText"
            />
          </label>
        </template>

        <div class="modal-actions">
          <button @click="close">
            Готово
          </button>
        </div>
      </div>
    </div>
  </Teleport>
</template>