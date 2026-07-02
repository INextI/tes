import axios from 'axios'

const API_BASE_URL = '/api'

export async function getStyleTemplates() {
  const { data } = await axios.get(`${API_BASE_URL}/style-templates`)
  return data
}

export async function getDefaultStyleTemplate() {
  const { data } = await axios.get(`${API_BASE_URL}/style-templates/default`)
  return data
}

export async function getStyleTemplate(id: number) {
  const { data } = await axios.get(`${API_BASE_URL}/style-templates/${id}`)
  return data
}

export async function createStyleTemplate(payload: {
  name: string
  description?: string
  config: any
}) {
  const { data } = await axios.post(`${API_BASE_URL}/style-templates`, payload)
  return data
}

export async function updateStyleTemplate(
  id: number,
  payload: {
    name: string
    description?: string
    config: any
  },
) {
  const { data } = await axios.put(`${API_BASE_URL}/style-templates/${id}`, payload)
  return data
}

export async function deleteStyleTemplate(id: number) {
  const { data } = await axios.delete(`${API_BASE_URL}/style-templates/${id}`)
  return data
}

export async function createDefaultStyleTemplate() {
  const { data } = await axios.post(`${API_BASE_URL}/style-templates/create-default`)
  return data
}