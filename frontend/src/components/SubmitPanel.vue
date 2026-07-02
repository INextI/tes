<script setup lang="ts">
import { computed, ref } from 'vue'
import { useFormatterStore } from '@/stores/formatterStore'
import {
  formatDocxWithCustomStyle,
  rebuildDocument,
  formatParsedBlocksWithCustomStyle
} from '@/api/formatterApi'

const store = useFormatterStore()

const isLoading = ref(false)
const errorMessage = ref('')

const canSubmit = computed(() => {
  return Boolean(store.file || store.documentId)
})

async function submit() {
  if (!canSubmit.value) {
    errorMessage.value = 'Загрузите DOCX-файл или создайте документ из шаблона'
    return
  }

  if (store.parsedDocument) {
    store.syncBlocksFromTree()
  }

  isLoading.value = true
  errorMessage.value = ''

  try {
    let blob: Blob

    if (store.parsedDocument && store.documentId && store.file) {
      blob = await rebuildDocument(
        store.documentId,
        store.parsedDocument,
        store.styleConfig,
        store.options,
      )
    } else if (store.parsedDocument && !store.file) {
      blob = await formatParsedBlocksWithCustomStyle(
        store.parsedDocument,
        store.styleConfig,
        store.options,
      )
    } else if (store.file) {
      blob = await formatDocxWithCustomStyle(
        store.file,
        store.styleConfig,
        store.options,
      )
    } else {
      throw new Error('Нет данных для формирования документа')
    }

    const url = URL.createObjectURL(blob)
    const link = document.createElement('a')

    link.href = url
    link.download = 'formatted_vkr.docx'
    link.click()

    URL.revokeObjectURL(url)
  } catch (error) {
    errorMessage.value = error instanceof Error
      ? error.message
      : 'Неизвестная ошибка'
  } finally {
    isLoading.value = false
  }
}
</script>

<template>
  <section class="card">
    <h2>3. Форматирование</h2>

    <button
      :disabled="isLoading || !canSubmit"
      @click="submit"
    >
      {{ isLoading ? 'Форматирование...' : 'Сформировать DOCX' }}
    </button>

    <p v-if="errorMessage" class="error">
      {{ errorMessage }}
    </p>
  </section>
</template>