<template>
  <section class="st-editor-section">
    <button
      type="button"
      class="st-editor-section-header"
      @click="opened = !opened"
    >
      <span>{{ title }}</span>
      <span>{{ opened ? '−' : '+' }}</span>
    </button>

    <div v-if="opened" class="st-editor-section-body">
      <slot />
    </div>
  </section>
</template>

<script setup lang="ts">
import { ref } from 'vue'

defineProps<{
  title: string
}>()

const opened = ref(false)
</script>