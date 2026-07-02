<template>
  <div>
    <TextStyleEditor v-model="model" />

    <div class="st-editor-grid">
      <label class="st-editor-field st-editor-checkbox-field">
        <input v-model="model.starts_new_page" class="st-editor-checkbox" type="checkbox" />
        Начинать с новой страницы
      </label>

      <label class="st-editor-field st-editor-checkbox-field">
        <input v-model="model.numbered" class="st-editor-checkbox" type="checkbox" />
        Нумеровать
      </label>

      <label class="st-editor-field">
        Уровень в содержании
        <input v-model.number="model.toc_level" class="st-editor-input" type="number" min="1" max="5" />
      </label>

      <label class="st-editor-field">
        Отступ перед после заголовка, pt
        <input v-model.number="model.space_before_if_after_heading_pt" class="st-editor-input" type="number" />
      </label>
    </div>
  </div>
</template>

<script setup lang="ts">
import TextStyleEditor from './TextStyleEditor.vue'

const model = defineModel<any>({ required: true })
</script>