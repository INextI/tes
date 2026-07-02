<template>
  <div>
    <TextStyleEditor v-model="model" />

    <div class="st-editor-grid">
      <label class="st-editor-field">
        Ширина колонки номера, см
        <input v-model.number="model.number_column_width_cm" class="st-editor-input" type="number" step="0.1" />
      </label>

      <label class="st-editor-field">
        Выравнивание номера
        <select v-model="model.number_alignment" class="st-editor-select">
          <option value="right">Справа</option>
          <option value="center">По центру</option>
          <option value="left">Слева</option>
        </select>
      </label>

      <label class="st-editor-field st-editor-checkbox-field">
        <input v-model="model.auto_number" class="st-editor-checkbox" type="checkbox" />
        Автоматическая нумерация
      </label>

      <label class="st-editor-field st-editor-checkbox-field">
        <input v-model="model.renumber_existing" class="st-editor-checkbox" type="checkbox" />
        Перенумеровывать существующие
      </label>

      <label class="st-editor-field st-editor-checkbox-field">
        <input v-model="model.use_invisible_table" class="st-editor-checkbox" type="checkbox" />
        Использовать невидимую таблицу
      </label>
    </div>
  </div>
</template>

<script setup lang="ts">
import TextStyleEditor from './TextStyleEditor.vue'

const model = defineModel<any>({ required: true })
</script>