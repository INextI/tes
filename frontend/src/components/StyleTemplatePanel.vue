<template>
  <section class="st-editor-panel">
    <div class="st-editor-panel-header">
      <div>
        <h2 class="st-editor-panel-title">Шаблон оформления</h2>
        <p class="st-editor-panel-description">
          Выберите стиль из базы или отредактируйте его параметры.
        </p>
      </div>

      <button
        type="button"
        class="st-editor-button"
        @click="showEditor = !showEditor"
      >
        {{ showEditor ? 'Скрыть редактор' : 'Редактировать стиль' }}
      </button>
    </div>

    <label class="st-editor-field">
      Стиль оформления
      <select
        v-model="selectedStyleTemplateId"
        class="st-editor-select"
        @change="loadSelectedStyleTemplate"
      >
        <option
          v-for="template in styleTemplates"
          :key="template.id"
          :value="template.id"
        >
          {{ template.name }}
        </option>
      </select>
    </label>

    <StyleTemplateEditor
      v-if="showEditor && selectedStyleTemplate"
      :template-id="selectedStyleTemplate.id"
      :initial-name="selectedStyleTemplate.name"
      :initial-description="selectedStyleTemplate.description"
      :initial-config="selectedStyleTemplate.config"
      @saved="onStyleSaved"
    />
  </section>
</template>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import StyleTemplateEditor from '@/components/StyleTemplateEditor.vue'
import { getStyleTemplate, getStyleTemplates } from '@/api/styleTemplates'

const styleTemplates = ref<any[]>([])
const selectedStyleTemplateId = ref<number | null>(null)
const selectedStyleTemplate = ref<any | null>(null)
const showEditor = ref(false)

async function loadStyleTemplates() {
  styleTemplates.value = await getStyleTemplates()

  const defaultTemplate = styleTemplates.value.find((template) => template.is_default)
  const firstTemplate = styleTemplates.value[0]
  const templateToSelect = defaultTemplate ?? firstTemplate

  if (templateToSelect) {
    selectedStyleTemplateId.value = templateToSelect.id
    await loadSelectedStyleTemplate()
  }
}

async function loadSelectedStyleTemplate() {
  if (!selectedStyleTemplateId.value) return

  selectedStyleTemplate.value = await getStyleTemplate(
    Number(selectedStyleTemplateId.value),
  )
}

async function onStyleSaved(saved: any) {
  await loadStyleTemplates()

  selectedStyleTemplateId.value = saved.id
  await loadSelectedStyleTemplate()
}

onMounted(loadStyleTemplates)
</script>

<style src="@/assets/style-template-editor.css"></style>