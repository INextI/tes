<template>
  <div class="st-editor-grid">
    <label class="st-editor-field">
      Ширина страницы, см
      <input v-model.number="model.page_width_cm" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field">
      Высота страницы, см
      <input v-model.number="model.page_height_cm" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field">
      Верхнее поле, см
      <input v-model.number="model.top_margin_cm" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field">
      Нижнее поле, см
      <input v-model.number="model.bottom_margin_cm" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field">
      Левое поле, см
      <input v-model.number="model.left_margin_cm" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field">
      Правое поле, см
      <input v-model.number="model.right_margin_cm" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field st-editor-checkbox-field">
      <input v-model="model.mirror_margins" class="st-editor-checkbox" type="checkbox" />
      Зеркальные поля
    </label>
  </div>
</template>

<script setup lang="ts">
const model = defineModel<any>({ required: true })
</script>