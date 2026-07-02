<script setup lang="ts">
import { useFormatterStore } from '@/stores/formatterStore'

const store = useFormatterStore()
</script>

<template>
  <section class="card">
    <h2>2. Параметры документа</h2>

    <label>
      <input
        v-model="store.options.add_page_numbers"
        type="checkbox"
      />
      Добавить нумерацию страниц
    </label>

    <label>
      Нумерация с страницы
      <input
        v-model.number="store.options.page_numbers_start_page"
        type="number"
        min="1"
      />
    </label>

    <label>
      Начальный номер
      <input
        v-model.number="store.options.page_number_start_value"
        type="number"
        min="1"
      />
    </label>

    <label>
      <input
        v-model="store.options.add_table_of_contents"
        type="checkbox"
      />
      Добавить содержание
    </label>
  </section>
</template>