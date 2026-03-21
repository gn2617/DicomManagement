<template>
  <div class="table-responsive">
    <table class="table table-hover table-sm align-middle mb-0">
      <thead class="table-dark">
        <tr>
          <th class="text-uppercase small fw-semibold text-secondary">Patient</th>
          <th class="text-uppercase small fw-semibold text-secondary">Description</th>
          <th class="text-uppercase small fw-semibold text-secondary">Date</th>
          <th class="text-uppercase small fw-semibold text-secondary">Accession</th>
          <th class="text-uppercase small fw-semibold text-secondary">Physician</th>
          <th class="text-uppercase small fw-semibold text-secondary">Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="study in studies"
          :key="study.id"
          style="cursor: pointer;"
          @click="$emit('select', study)"
        >
          <td>{{ study.patient_id || '—' }}</td>
          <td>{{ study.study_description || 'No description' }}</td>
          <td>{{ study.study_date || '—' }}</td>
          <td>{{ study.accession_number || '—' }}</td>
          <td>{{ study.referring_physician || '—' }}</td>
          <td @click.stop>
            <button
              v-if="canDelete"
              class="btn btn-outline-danger btn-sm"
              @click="$emit('delete', study)"
            >
              <i class="bi bi-trash"></i>
            </button>
          </td>
        </tr>
        <tr v-if="studies.length === 0">
          <td colspan="6" class="text-center text-secondary py-4">No studies found.</td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { useAuthStore } from '@/stores/auth.js'

defineProps({
  studies: {
    type: Array,
    default: () => [],
  },
})
defineEmits(['select', 'delete'])

const auth = useAuthStore()
const canDelete = auth.canDelete
</script>
