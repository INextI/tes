<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { useFormatterStore } from '@/stores/formatterStore'
import {
  createDefaultStructureTemplate,
  createDocumentFromTemplate,
  getStructureTemplates,
} from '@/api/structureTemplates'

const store = useFormatterStore()

const opened = ref(false)
const templates = ref<any[]>([])
const selectedTemplateId = ref<number | null>(null)
const loading = ref(false)

async function loadTemplates() {
  templates.value = await getStructureTemplates()

  if (!templates.value.length) {
    const created = await createDefaultStructureTemplate()
    templates.value = [created]
  }

  const defaultTemplate = templates.value.find((template) => template.is_default)
  selectedTemplateId.value = defaultTemplate?.id ?? templates.value[0]?.id ?? null
}

async function toggle() {
  opened.value = !opened.value

  if (opened.value && !templates.value.length) {
    await loadTemplates()
  }
}

async function createFromTemplate() {
  if (!selectedTemplateId.value) return

  loading.value = true

  try {
    const parsed = await createDocumentFromTemplate(selectedTemplateId.value)
    store.setDocumentFromTemplate(parsed)
  } finally {
    loading.value = false
  }
}

onMounted(loadTemplates)
</script>

<template>
  <section class="create-doc-card">
    <div class="create-doc-header">
      <div>
        <h2>Создание документа</h2>
        <p>
          Можно загрузить DOCX-файл или начать работу с готового шаблона структуры.
        </p>
      </div>

      <button class="create-doc-button" type="button" @click="toggle">
        {{ opened ? 'Скрыть' : 'Создать с чистого листа' }}
      </button>
    </div>

    <div v-if="opened" class="create-doc-body">
      <label>
        Шаблон структуры
        <select v-model="selectedTemplateId" class="create-doc-select">
          <option
            v-for="template in templates"
            :key="template.id"
            :value="template.id"
          >
            {{ template.name }}
          </option>
        </select>
      </label>

      <button
        class="create-doc-button create-doc-button-primary"
        type="button"
        :disabled="loading || !selectedTemplateId"
        @click="createFromTemplate"
        >
        {{ loading ? 'Создание...' : 'Создать документ' }}
      </button>
    </div>

    <p v-if="store.documentId && !store.file" class="create-doc-status">
      Создан документ из шаблона.
    </p>
  </section>
</template>

<style scoped>
.create-doc-card {
  display: flex;
  flex-direction: column;
  gap: 16px;
  background: #ffffff;
  border: 1px solid #e5e7eb;
  border-radius: 18px;
  padding: 20px;
}

.create-doc-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}

.create-doc-body {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 12px;
  align-items: end;
}

.create-doc-select,
.create-doc-button {
  height: 38px;
  border: 1px solid #cbd5e1;
  border-radius: 10px;
  padding: 0 12px;
  background: #ffffff;
  color: #0f172a;
  cursor: pointer;
}

.create-doc-button-primary {
  background: #0f172a;
  color: white;
  border-color: #0f172a;
}

.create-doc-button:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}
</style>