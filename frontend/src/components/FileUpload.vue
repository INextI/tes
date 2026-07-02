<script setup lang="ts">
import { useFormatterStore } from '@/stores/formatterStore'

const store = useFormatterStore()

function handleFileChange(event: Event) {
  const input = event.target as HTMLInputElement
  const file = input.files?.[0] ?? null
  store.setFile(file)
}
</script>

<template>
  <section class="card">
    <h2>1. Загрузка документа</h2>

    <input
      type="file"
      accept=".docx"
      @change="handleFileChange"
    />

    <p v-if="store.file">
      Выбран файл: <strong>{{ store.file.name }}</strong>
    </p>
  </section>
</template>