<template>
  <div class="thumbnail-card" @click="downloadInstance" :title="tooltipText">
    <!-- Thumbnail image or placeholder -->
    <div class="img-wrapper">
      <img
        v-if="instance.thumbnail_path"
        :src="`/api/instances/${instance.id}/thumbnail`"
        :alt="`Instance ${instance.instance_number}`"
        loading="lazy"
        @error="imgError = true"
      />
      <div v-else class="no-thumb">
        <span>📄</span>
        <small>No preview</small>
      </div>
    </div>

    <!-- Instance info footer -->
    <div class="card-footer">
      <span class="inst-num">#{{ instance.instance_number ?? '?' }}</span>
      <span class="download-hint">⬇ Click to download</span>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import api from '@/api/axios.js'

const props = defineProps({
  instance: {
    type: Object,
    required: true,
  },
})

const imgError = ref(false)

const tooltipText = computed(() => {
  const i = props.instance
  return `Instance #${i.instance_number ?? '?'} | ${i.rows ?? '?'}×${i.columns ?? '?'} — Click to download .dcm`
})

async function downloadInstance() {
  try {
    const res = await api.get(`/instances/${props.instance.id}/download`, {
      responseType: 'blob',
    })
    const url = URL.createObjectURL(res.data)
    const a = document.createElement('a')
    a.href = url
    // Suggest filename so user sees it before saving
    a.download = `instance_${props.instance.sop_instance_uid || props.instance.id}.dcm`
    a.click()
    URL.revokeObjectURL(url)
  } catch {
    alert('Failed to download DICOM file.')
  }
}
</script>

<style scoped>
.thumbnail-card {
  background: #0f1117;
  border: 1px solid #2d3748;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: border-color 0.2s, transform 0.15s;
  user-select: none;
}

.thumbnail-card:hover {
  border-color: #4299e1;
  transform: translateY(-2px);
}

.img-wrapper {
  width: 100%;
  aspect-ratio: 1 / 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: #000;
  overflow: hidden;
}

.img-wrapper img {
  width: 100%;
  height: 100%;
  object-fit: contain;
  display: block;
}

.no-thumb {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 0.25rem;
  color: #4a5568;
  font-size: 2rem;
}

.no-thumb small {
  font-size: 0.65rem;
  color: #4a5568;
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.35rem 0.6rem;
  background: #1a202c;
  border-top: 1px solid #2d3748;
}

.inst-num {
  font-size: 0.7rem;
  color: #a0aec0;
  font-weight: 600;
}

.download-hint {
  font-size: 0.65rem;
  color: #4a5568;
}

.thumbnail-card:hover .download-hint {
  color: #63b3ed;
}
</style>
