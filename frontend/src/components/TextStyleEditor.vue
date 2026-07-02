<template>
  <div class="st-editor-grid">
    <label class="st-editor-field">
      Шрифт
      <input v-model="model.font_name" class="st-editor-input" />
    </label>

    <label class="st-editor-field">
      Размер
      <input v-model.number="model.font_size" class="st-editor-input" type="number" />
    </label>

    <ColorField v-model="model.font_color" label="Цвет текста" />

    <label class="st-editor-field">
      Выравнивание
      <select v-model="model.alignment" class="st-editor-select">
        <option value="left">Слева</option>
        <option value="center">По центру</option>
        <option value="right">Справа</option>
        <option value="justify">По ширине</option>
      </select>
    </label>

    <label class="st-editor-field">
      Отступ первой строки, см
      <input v-model.number="model.first_line_indent_cm" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field">
      Межстрочный интервал
      <input v-model.number="model.line_spacing" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field">
      До, pt
      <input v-model.number="model.space_before_pt" class="st-editor-input" type="number" />
    </label>

    <label class="st-editor-field">
      После, pt
      <input v-model.number="model.space_after_pt" class="st-editor-input" type="number" />
    </label>

    <label class="st-editor-field st-editor-checkbox-field">
      <input v-model="model.bold" class="st-editor-checkbox" type="checkbox" />
      Жирный
    </label>

    <label class="st-editor-field st-editor-checkbox-field">
      <input v-model="model.italic" class="st-editor-checkbox" type="checkbox" />
      Курсив
    </label>

    <label class="st-editor-field st-editor-checkbox-field">
      <input v-model="model.underline" class="st-editor-checkbox" type="checkbox" />
      Подчёркивание
    </label>

    <label class="st-editor-field st-editor-checkbox-field">
      <input v-model="model.uppercase" class="st-editor-checkbox" type="checkbox" />
      Заглавные буквы
    </label>
  </div>
</template>

<script setup lang="ts">
import ColorField from './ColorField.vue'

const model = defineModel<any>({ required: true })
</script>