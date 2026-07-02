import axios from 'axios'

const API_BASE_URL = '/api'

export async function getStructureTemplates() {
  const { data } = await axios.get(`${API_BASE_URL}/structure-templates`)
  return data
}

export async function getStructureTemplate(id: number) {
  const { data } = await axios.get(`${API_BASE_URL}/structure-templates/${id}`)
  return data
}

export async function createStructureTemplate(payload: {
  name: string
  description?: string
  structure: any
  is_default?: boolean
}) {
  const { data } = await axios.post(`${API_BASE_URL}/structure-templates`, payload)
  return data
}

export async function updateStructureTemplate(
  id: number,
  payload: {
    name?: string
    description?: string
    structure?: any
    is_default?: boolean
  },
) {
  const { data } = await axios.put(`${API_BASE_URL}/structure-templates/${id}`, payload)
  return data
}

export async function deleteStructureTemplate(id: number) {
  const { data } = await axios.delete(`${API_BASE_URL}/structure-templates/${id}`)
  return data
}

export async function createDefaultStructureTemplate() {
  const { data } = await axios.post(`${API_BASE_URL}/structure-templates/create-default`)
  return data
}

export async function createDocumentFromTemplate(templateId: number) {
  const { data } = await axios.post(`${API_BASE_URL}/documents/create-from-template`, {
    template_id: templateId,
  })

  return data
}