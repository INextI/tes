<template>
  <label class="st-editor-field">
    <span>{{ label }}</span>

    <div class="st-editor-color">
      <input
        type="color"
        :value="htmlColor"
        class="st-editor-color-picker"
        @input="onColorInput"
      />

      <input
        :value="wordColor"
        class="st-editor-color-code"
        maxlength="6"
        @input="onCodeInput"
      />
    </div>
  </label>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  label: string
  modelValue: string
}>()

const emit = defineEmits<{
  'update:modelValue': [value: string]
}>()

const wordColor = computed(() => normalizeWordColor(props.modelValue))
const htmlColor = computed(() => `#${wordColor.value}`)

function normalizeWordColor(value?: string) {
  return (value || '000000')
    .replace('#', '')
    .trim()
    .toUpperCase()
    .padEnd(6, '0')
    .slice(0, 6)
}

function onColorInput(event: Event) {
  const value = (event.target as HTMLInputElement).value
  emit('update:modelValue', normalizeWordColor(value))
}

function onCodeInput(event: Event) {
  const value = (event.target as HTMLInputElement).value
  emit('update:modelValue', normalizeWordColor(value))
}
</script>