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
