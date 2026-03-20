<template>
  <div class="study-detail">
    <div class="back-link">
      <router-link to="/studies">← Back to Worklist</router-link>
    </div>

    <div v-if="loading" class="state-msg">Loading…</div>
    <div v-else-if="error" class="state-msg error">{{ error }}</div>

    <template v-else-if="study">
      <!-- Study header -->
      <div class="study-header">
        <div>
          <h2>{{ study.study_description || 'No description' }}</h2>
          <p class="meta">
            Date: <strong>{{ study.study_date || '—' }}</strong>
            &nbsp;|&nbsp; Accession: <strong>{{ study.accession_number || '—' }}</strong>
            &nbsp;|&nbsp; Physician: <strong>{{ study.referring_physician || '—' }}</strong>
          </p>
        </div>
        <div class="header-actions">
          <button class="btn-download" @click="downloadStudy">
            ⬇ Download Study (.zip)
          </button>
        </div>
      </div>

      <!-- Series loop -->
      <div v-for="s in seriesList" :key="s.id" class="series-block">
        <div class="series-header">
          <span class="modality-badge">{{ s.modality || '?' }}</span>
          <span>{{ s.series_description || 'Series ' + s.series_number }}</span>
          <span class="series-count">{{ instancesFor(s.id).length }} images</span>
        </div>

        <!-- Instance thumbnails grid -->
        <div class="thumbnails-grid">
          <DicomThumbnail
            v-for="inst in instancesFor(s.id)"
            :key="inst.id"
            :instance="inst"
          />
        </div>
      </div>

      <div v-if="seriesList.length === 0" class="state-msg">
        No series found for this study.
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import api from '@/api/axios.js'
import DicomThumbnail from '@/components/DicomThumbnail.vue'

const props = defineProps({ id: String })
const route = useRoute()
const studyId = computed(() => props.id || route.params.id)

const study = ref(null)
const seriesList = ref([])
const instances = ref([])  // all instances for this study
const loading = ref(true)
const error = ref(null)

onMounted(async () => {
  try {
    const [studyRes, seriesRes] = await Promise.all([
      api.get(`/studies/${studyId.value}`),
      api.get('/series', { params: { study_id: studyId.value, limit: 500 } }),
    ])
    study.value = studyRes.data
    seriesList.value = seriesRes.data

    // Load instances for all series
    const instResults = await Promise.all(
      seriesList.value.map((s) =>
        api.get('/instances', { params: { series_id: s.id, limit: 1000 } })
      )
    )
    instances.value = instResults.flatMap((r) => r.data)
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load study'
  } finally {
    loading.value = false
  }
})

function instancesFor(seriesId) {
  return instances.value.filter((i) => i.series_id === seriesId)
}

async function downloadStudy() {
  try {
    const res = await api.get(`/studies/${studyId.value}/download`, {
      responseType: 'blob',
    })
    const url = URL.createObjectURL(res.data)
    const a = document.createElement('a')
    a.href = url
    a.download = `study_${studyId.value}.zip`
    a.click()
    URL.revokeObjectURL(url)
  } catch {
    alert('Failed to download study.')
  }
}
</script>

<style scoped>
.study-detail {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.back-link a {
  color: #63b3ed;
  font-size: 0.875rem;
}

.study-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
  background: #1e2433;
  border: 1px solid #2d3748;
  border-radius: 10px;
  padding: 1.25rem 1.5rem;
}

.study-header h2 {
  font-size: 1.25rem;
  font-weight: 700;
  margin-bottom: 0.4rem;
}

.meta {
  color: #a0aec0;
  font-size: 0.875rem;
}

.btn-download {
  padding: 0.6rem 1.1rem;
  background: #2b6cb0;
  color: white;
  border: none;
  border-radius: 7px;
  font-size: 0.875rem;
  white-space: nowrap;
  transition: background 0.2s;
}

.btn-download:hover {
  background: #2c5282;
}

.series-block {
  background: #1e2433;
  border: 1px solid #2d3748;
  border-radius: 10px;
  padding: 1rem 1.25rem;
}

.series-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin-bottom: 1rem;
  font-size: 0.9rem;
}

.modality-badge {
  background: #2c5282;
  color: #bee3f8;
  padding: 0.2rem 0.6rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 700;
  letter-spacing: 0.05em;
}

.series-count {
  margin-left: auto;
  color: #718096;
  font-size: 0.8rem;
}

.thumbnails-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(140px, 1fr));
  gap: 0.75rem;
}

.state-msg {
  color: #718096;
  text-align: center;
  padding: 2rem;
}

.state-msg.error {
  color: #fc8181;
}
</style>
