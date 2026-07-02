<template>
  <div>
    <TextStyleEditor v-model="model" />

    <div class="st-editor-grid">
      <label class="st-editor-field">
        Левый отступ, см
        <input v-model.number="model.left_indent_cm" class="st-editor-input" type="number" step="0.1" />
      </label>

      <label class="st-editor-field">
        Висячий отступ, см
        <input v-model.number="model.hanging_indent_cm" class="st-editor-input" type="number" step="0.1" />
      </label>

      <label class="st-editor-field">
        Символ маркера
        <input v-model="model.bullet_character" class="st-editor-input" />
      </label>

      <label class="st-editor-field">
        Шрифт маркера
        <input v-model="model.bullet_font_name" class="st-editor-input" />
      </label>
    </div>
  </div>
</template>

<script setup lang="ts">
import TextStyleEditor from './TextStyleEditor.vue'

const model = defineModel<any>({ required: true })
</script>