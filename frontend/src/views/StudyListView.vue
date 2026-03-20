<template>
  <div class="study-list">
    <div class="page-header">
      <h2>Study Worklist</h2>
      <span class="count">{{ studies.length }} studies</span>
    </div>

    <!-- Filters -->
    <div class="filters">
      <input
        v-model="store.filters.description"
        placeholder="Search description…"
        @input="debouncedFetch"
      />
      <input
        v-model="store.filters.modality"
        placeholder="Modality (CT, MR, DX…)"
        @input="debouncedFetch"
      />
      <input
        v-model="store.filters.date_from"
        type="date"
        title="From date"
        @change="store.fetchStudies()"
      />
      <input
        v-model="store.filters.date_to"
        type="date"
        title="To date"
        @change="store.fetchStudies()"
      />
      <button class="btn-secondary" @click="clearFilters">Clear</button>
    </div>

    <!-- Loading -->
    <div v-if="store.loading" class="state-msg">Loading…</div>
    <div v-else-if="store.error" class="state-msg error">{{ store.error }}</div>

    <!-- Table -->
    <StudyTable
      v-else
      :studies="studies"
      @select="goToStudy"
      @delete="handleDelete"
    />

    <!-- Pagination -->
    <div class="pagination">
      <button
        class="btn-secondary"
        :disabled="store.filters.skip === 0"
        @click="prevPage"
      >
        ← Previous
      </button>
      <span>Page {{ currentPage }}</span>
      <button
        class="btn-secondary"
        :disabled="studies.length < store.filters.limit"
        @click="nextPage"
      >
        Next →
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useStudiesStore } from '@/stores/studies.js'
import { useAuthStore } from '@/stores/auth.js'
import StudyTable from '@/components/StudyTable.vue'

const store = useStudiesStore()
const auth = useAuthStore()
const router = useRouter()

const studies = computed(() => store.studies)
const currentPage = computed(() =>
  Math.floor(store.filters.skip / store.filters.limit) + 1
)

onMounted(() => store.fetchStudies())

let debounceTimer = null
function debouncedFetch() {
  clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    store.filters.skip = 0
    store.fetchStudies()
  }, 400)
}

function clearFilters() {
  store.filters.description = ''
  store.filters.modality = ''
  store.filters.date_from = ''
  store.filters.date_to = ''
  store.filters.skip = 0
  store.fetchStudies()
}

function goToStudy(study) {
  router.push({ name: 'StudyDetail', params: { id: study.id } })
}

async function handleDelete(study) {
  if (!confirm(`Soft-delete study "${study.study_description || study.study_instance_uid}"?`))
    return
  await store.softDeleteStudy(study.id)
}

function prevPage() {
  store.filters.skip = Math.max(0, store.filters.skip - store.filters.limit)
  store.fetchStudies()
}

function nextPage() {
  store.filters.skip += store.filters.limit
  store.fetchStudies()
}
</script>

<style scoped>
.study-list {
  display: flex;
  flex-direction: column;
  gap: 1.25rem;
}

.page-header {
  display: flex;
  align-items: baseline;
  gap: 1rem;
}

.page-header h2 {
  font-size: 1.5rem;
  font-weight: 700;
}

.count {
  color: #718096;
  font-size: 0.875rem;
}

.filters {
  display: flex;
  flex-wrap: wrap;
  gap: 0.75rem;
}

.filters input {
  padding: 0.55rem 0.8rem;
  background: #1e2433;
  border: 1px solid #2d3748;
  border-radius: 6px;
  color: #e2e8f0;
  font-size: 0.875rem;
  outline: none;
  flex: 1;
  min-width: 160px;
}

.filters input:focus {
  border-color: #4299e1;
}

.btn-secondary {
  padding: 0.5rem 1rem;
  background: #2d3748;
  color: #e2e8f0;
  border: 1px solid #4a5568;
  border-radius: 6px;
  font-size: 0.875rem;
  transition: background 0.2s;
}

.btn-secondary:hover:not(:disabled) {
  background: #4a5568;
}

.btn-secondary:disabled {
  opacity: 0.4;
  cursor: not-allowed;
}

.state-msg {
  color: #718096;
  padding: 2rem;
  text-align: center;
}

.state-msg.error {
  color: #fc8181;
}

.pagination {
  display: flex;
  align-items: center;
  gap: 1rem;
  justify-content: center;
  color: #a0aec0;
  font-size: 0.875rem;
}
</style>
