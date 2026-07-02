<script setup lang="ts">
import { useFormatterStore } from '@/stores/formatterStore'

const store = useFormatterStore()
</script>

<template>
  <section class="card">
    <h2>3. Стили оформления</h2>

    <h3>Поля страницы</h3>

    <div class="grid">
      <label>
        Верхнее поле, см
        <input v-model.number="store.styleConfig.page.top_margin_cm" type="number" step="0.1" />
      </label>

      <label>
        Нижнее поле, см
        <input v-model.number="store.styleConfig.page.bottom_margin_cm" type="number" step="0.1" />
      </label>

      <label>
        Левое поле, см
        <input v-model.number="store.styleConfig.page.left_margin_cm" type="number" step="0.1" />
      </label>

      <label>
        Правое поле, см
        <input v-model.number="store.styleConfig.page.right_margin_cm" type="number" step="0.1" />
      </label>
    </div>

    <h3>Основной текст</h3>

    <div class="grid">
      <label>
        Шрифт
        <input v-model="store.styleConfig.normal.font_name" />
      </label>

      <label>
        Размер
        <input v-model.number="store.styleConfig.normal.font_size" type="number" />
      </label>

      <label>
        Межстрочный интервал
        <input v-model.number="store.styleConfig.normal.line_spacing" type="number" step="0.1" />
      </label>

      <label>
        Абзацный отступ, см
        <input v-model.number="store.styleConfig.normal.first_line_indent_cm" type="number" step="0.1" />
      </label>
    </div>
  </section>
</template>