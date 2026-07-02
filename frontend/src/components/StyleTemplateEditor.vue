<template>
  <div class="st-editor">
    <div class="st-editor-top">
      <label class="st-editor-field">
        Название стиля
        <input v-model="templateName" class="st-editor-input" />
      </label>

      <label class="st-editor-field">
        Описание
        <input v-model="templateDescription" class="st-editor-input" />
      </label>

      <button class="st-editor-button" type="button" @click="saveAsNew">
        Сохранить как новый
      </button>

      <button
        v-if="templateId"
        class="st-editor-button"
        type="button"
        @click="updateCurrent"
      >
        Обновить текущий
      </button>
    </div>

    <StyleSection title="Страница">
      <PageStyleEditor v-model="config.page" />
    </StyleSection>

    <StyleSection title="Основной текст">
      <TextStyleEditor v-model="config.normal" />
    </StyleSection>

    <StyleSection title="Заголовки">
      <h4 class="st-editor-subtitle">Структурные разделы</h4>
      <HeadingStyleEditor v-model="config.headings.structural" />

      <h4 class="st-editor-subtitle">Главы</h4>
      <HeadingStyleEditor v-model="config.headings.chapter" />

      <h4 class="st-editor-subtitle">Подразделы</h4>
      <HeadingStyleEditor v-model="config.headings.section" />

      <h4 class="st-editor-subtitle">Подпункты</h4>
      <HeadingStyleEditor v-model="config.headings.subsection" />
    </StyleSection>

    <StyleSection title="Списки">
      <ListStyleEditor v-model="config.list_item" />
    </StyleSection>

    <StyleSection title="Таблицы">
      <TableStyleEditor v-model="config.table" />
    </StyleSection>

    <StyleSection title="Формулы">
      <FormulaStyleEditor v-model="config.formula" />
    </StyleSection>

    <StyleSection title="Содержание">
      <TocStyleEditor v-model="config.toc" />
    </StyleSection>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'

import StyleSection from './StyleSection.vue'
import TextStyleEditor from './TextStyleEditor.vue'
import PageStyleEditor from './PageStyleEditor.vue'
import HeadingStyleEditor from './HeadingStyleEditor.vue'
import TableStyleEditor from './TableStyleEditor.vue'
import FormulaStyleEditor from './FormulaStyleEditor.vue'
import ListStyleEditor from './ListStyleEditor.vue'
import TocStyleEditor from './TocStyleEditor.vue'

import { createStyleTemplate, updateStyleTemplate } from '@/api/styleTemplates'

const props = defineProps<{
  initialConfig: any
  initialName?: string
  initialDescription?: string
  templateId?: number | null
}>()

const emit = defineEmits<{
  saved: [template: any]
}>()

const templateId = ref(props.templateId ?? null)
const templateName = ref(props.initialName ?? 'Новый стиль')
const templateDescription = ref(props.initialDescription ?? '')
const config = ref(JSON.parse(JSON.stringify(props.initialConfig)))

async function saveAsNew() {
  const saved = await createStyleTemplate({
    name: templateName.value,
    description: templateDescription.value,
    config: config.value,
  })

  emit('saved', saved)
}

async function updateCurrent() {
  if (!templateId.value) return

  const saved = await updateStyleTemplate(templateId.value, {
    name: templateName.value,
    description: templateDescription.value,
    config: config.value,
  })

  emit('saved', saved)
}
</script>