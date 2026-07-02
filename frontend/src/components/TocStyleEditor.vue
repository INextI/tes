<template>
  <div>
    <h4 class="st-editor-subtitle">Заголовок содержания</h4>
    <TextStyleEditor v-model="model.title" />

    <div class="st-editor-grid">
      <label class="st-editor-field">
        Максимальный уровень
        <input v-model.number="model.max_level" class="st-editor-input" type="number" min="1" max="5" />
      </label>

      <label class="st-editor-field st-editor-checkbox-field">
        <input v-model="model.hyperlink" class="st-editor-checkbox" type="checkbox" />
        Гиперссылки
      </label>
    </div>
  </div>
</template>

<script setup lang="ts">
import TextStyleEditor from './TextStyleEditor.vue'

const model = defineModel<any>({ required: true })
</script>