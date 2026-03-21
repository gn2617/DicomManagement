<template>
  <div>
    <router-link to="/studies" class="btn btn-link btn-sm ps-0 mb-3">
      <i class="bi bi-arrow-left me-1"></i>Back to Worklist
    </router-link>

    <div v-if="loading" class="text-center py-5 text-secondary">
      <span class="spinner-border me-2" role="status"></span>Loading…
    </div>
    <div v-else-if="error" class="alert alert-danger" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
    </div>

    <template v-else-if="patient">
      <!-- Patient info card -->
      <div class="card mb-4">
        <div class="card-body">
          <h2 class="h5 fw-bold mb-2">
            <i class="bi bi-person-circle me-2"></i>{{ patient.patient_name || 'Unknown Patient' }}
          </h2>
          <p class="text-secondary small mb-0">
            <span class="me-3"><i class="bi bi-credit-card me-1"></i>{{ patient.patient_id }}</span>
            <span class="me-3"><i class="bi bi-calendar3 me-1"></i>{{ patient.birth_date || '—' }}</span>
            <span><i class="bi bi-gender-ambiguous me-1"></i>{{ patient.sex || '—' }}</span>
          </p>
        </div>
      </div>

      <!-- Studies list -->
      <h3 class="h6 text-uppercase text-secondary fw-semibold mb-3">
        Studies
        <span class="badge bg-secondary ms-1">{{ studies.length }}</span>
      </h3>

      <div v-if="studies.length === 0" class="text-center text-secondary py-5">
        No studies found for this patient.
      </div>

      <div
        v-for="study in studies"
        :key="study.id"
        class="card mb-3 study-card"
        style="cursor: pointer;"
        @click="$router.push(`/studies/${study.id}`)"
      >
        <div class="card-body d-flex flex-column flex-sm-row justify-content-between align-items-start gap-2">
          <div>
            <p class="fw-semibold mb-1">{{ study.study_description || 'No description' }}</p>
            <p class="text-secondary small mb-0">
              <span class="me-3"><i class="bi bi-calendar3 me-1"></i>{{ study.study_date || '—' }}</span>
              <span class="me-3"><i class="bi bi-file-text me-1"></i>{{ study.accession_number || '—' }}</span>
              <span><i class="bi bi-person-badge me-1"></i>{{ study.referring_physician || '—' }}</span>
            </p>
          </div>
          <i class="bi bi-chevron-right text-secondary flex-shrink-0 align-self-center"></i>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '@/api/axios.js'

const props = defineProps({ id: String })

const patient = ref(null)
const studies = ref([])
const loading = ref(true)
const error = ref(null)

onMounted(async () => {
  try {
    const [patientRes, studiesRes] = await Promise.all([
      api.get(`/patients/${props.id}`),
      api.get(`/patients/${props.id}/studies`, { params: { limit: 500 } }),
    ])
    patient.value = patientRes.data
    studies.value = studiesRes.data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load patient'
  } finally {
    loading.value = false
  }
})
</script>
