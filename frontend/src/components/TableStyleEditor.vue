<template>
  <div class="st-editor-grid">
    <label class="st-editor-field">
      Стиль Word
      <input v-model="model.style_name" class="st-editor-input" />
    </label>

    <label class="st-editor-field">
      Шрифт
      <input v-model="model.font_name" class="st-editor-input" />
    </label>

    <label class="st-editor-field">
      Размер
      <input v-model.number="model.font_size" class="st-editor-input" type="number" />
    </label>

    <label class="st-editor-field">
      Выравнивание
      <select v-model="model.alignment" class="st-editor-select">
        <option value="left">Слева</option>
        <option value="center">По центру</option>
        <option value="right">Справа</option>
      </select>
    </label>

    <label class="st-editor-field">
      Межстрочный интервал
      <input v-model.number="model.line_spacing" class="st-editor-input" type="number" step="0.1" />
    </label>

    <label class="st-editor-field">
      Отступ до таблицы, pt
      <input v-model.number="model.spacing_before_pt" class="st-editor-input" type="number" />
    </label>

    <label class="st-editor-field">
      Отступ после таблицы, pt
      <input v-model.number="model.spacing_after_pt" class="st-editor-input" type="number" />
    </label>

    <ColorField v-model="model.font_color" label="Цвет текста" />

    <label class="st-editor-field">
      Вертикальное выравнивание
      <select v-model="model.cell_vertical_alignment" class="st-editor-select">
        <option value="top">Сверху</option>
        <option value="center">По центру</option>
        <option value="bottom">Снизу</option>
      </select>
    </label>
  </div>
</template>

<script setup lang="ts">
import ColorField from './ColorField.vue'

const model = defineModel<any>({ required: true })
</script>