<script setup lang="ts">
import FileUpload from '@/components/FileUpload.vue'
import FormattingOptions from '@/components/FormattingOptions.vue'
import StyleEditor from '@/components/StyleEditor.vue'
import SubmitPanel from '@/components/SubmitPanel.vue'
import StructurePreview from '@/components/StructurePreview.vue'
import StyleTemplatePanel from '@/components/StyleTemplatePanel.vue'
import CreateDocumentPanel from '@/components/CreateDocumentPanel.vue'

function onDocumentCreated(payload: any) {
  console.log('created document', payload)
}
</script>

<template>
  <main class="page">
    <header class="hero">
      <h1>Шаблонизатор научных документов</h1>
      <p>
        Загрузите DOCX-файл, настройте параметры оформления и получите документ,
        приведенный к заданному шаблону.
      </p>
    </header>

    <FileUpload />
    <CreateDocumentPanel @created="onDocumentCreated" />
    <!-- <FormattingOptions /> -->
    <!-- <StyleEditor /> -->
    <StyleTemplatePanel />
    <StructurePreview />
    <SubmitPanel />
  </main>
</template>