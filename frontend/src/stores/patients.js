import { defineStore } from 'pinia'
import { ref } from 'vue'
import api from '@/api/axios.js'

export const usePatientsStore = defineStore('patients', () => {
  const loading = ref(false)
  const error = ref(null)

  async function fetchPatient(id) {
    loading.value = true
    error.value = null
    try {
      const res = await api.get(`/patients/${id}`)
      return res.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to load patient'
      return null
    } finally {
      loading.value = false
    }
  }

  async function fetchPatientStudies(id) {
    loading.value = true
    error.value = null
    try {
      const res = await api.get(`/patients/${id}/studies`, { params: { limit: 500 } })
      return res.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to load patient studies'
      return []
    } finally {
      loading.value = false
    }
  }

  return {
    loading,
    error,
    fetchPatient,
    fetchPatientStudies,
  }
})
