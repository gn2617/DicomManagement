<template>
  <div class="table-wrapper">
    <table class="study-table">
      <thead>
        <tr>
          <th>Patient</th>
          <th>Description</th>
          <th>Date</th>
          <th>Accession</th>
          <th>Physician</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="study in studies"
          :key="study.id"
          class="study-row"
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
              class="btn-sm danger"
              @click="$emit('delete', study)"
            >
              Delete
            </button>
          </td>
        </tr>
        <tr v-if="studies.length === 0">
          <td colspan="6" class="empty">No studies found.</td>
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

<style scoped>
.table-wrapper {
  overflow-x: auto;
  border: 1px solid #2d3748;
  border-radius: 10px;
}

.study-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

.study-table th {
  padding: 0.75rem 1rem;
  text-align: left;
  color: #718096;
  font-weight: 600;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  border-bottom: 1px solid #2d3748;
  background: #1a202c;
}

.study-table td {
  padding: 0.8rem 1rem;
  border-bottom: 1px solid #2d3748;
  color: #e2e8f0;
}

.study-row {
  cursor: pointer;
  transition: background 0.15s;
}

.study-row:hover {
  background: #1a2035;
}

.study-row:last-child td {
  border-bottom: none;
}

.empty {
  text-align: center;
  color: #718096;
  padding: 2.5rem;
}

.btn-sm {
  padding: 0.3rem 0.65rem;
  background: #2d3748;
  color: #fc8181;
  border: 1px solid #fc8181;
  border-radius: 5px;
  font-size: 0.8rem;
  transition: background 0.2s;
}

.btn-sm.danger:hover {
  background: #742a2a;
}
</style>
