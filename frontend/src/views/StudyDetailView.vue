<template>
  <div>
    <button @click="$router.back()" class="btn btn-link btn-sm ps-0 mb-4">
      <i class="bi bi-arrow-left me-1"></i>Back
    </button>

    <div v-if="loading" class="text-center py-5 text-secondary">
      <span class="spinner-border me-2" role="status"></span>Loading…
    </div>
    <div v-else-if="error" class="alert alert-danger" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
    </div>

    <template v-else-if="study">
      <!-- Study header card -->
      <div class="card mb-4 shadow-sm">
        <div
          class="card-body d-flex flex-column flex-sm-row justify-content-between align-items-start gap-3 py-4"
        >
          <div>
            <h2 class="h4 fw-bold mb-2">
              {{ study.study_description || "No description" }}
            </h2>
            <p class="text-secondary small mb-1">
              <span class="me-3"
                ><i class="bi bi-calendar3 me-1"></i
                >{{ study.study_date || "—" }}</span
              >
              <span class="me-3"
                ><i class="bi bi-file-text me-1"></i
                >{{ study.accession_number || "—" }}</span
              >
              <span
                ><i class="bi bi-person-badge me-1"></i
                >{{ study.referring_physician || "—" }}</span
              >
            </p>
            <router-link
              v-if="study.patient_id"
              :to="`/patients/${study.patient_id}`"
              class="small text-decoration-none"
            >
              <i class="bi bi-person-circle me-1"></i>View Patient
            </router-link>
          </div>
          <button
            class="btn btn-primary btn-sm flex-shrink-0"
            @click="downloadStudy"
          >
            <i class="bi bi-download me-1"></i>Download Study (.zip)
          </button>
        </div>
      </div>

      <!-- Series loop -->
      <div
        v-for="s in seriesList"
        :key="s.id"
        class="card mb-3 border-secondary"
      >
        <div class="card-header d-flex align-items-center gap-2 py-3">
          <span class="badge bg-primary">{{ s.modality || "?" }}</span>
          <span class="fw-semibold">{{
            s.series_description || "Series " + s.series_number
          }}</span>
          <span class="ms-auto badge bg-secondary"
            >{{ instancesFor(s.id).length }} images</span
          >
        </div>
        <div class="card-body">
          <div
            class="row row-cols-2 row-cols-sm-3 row-cols-md-4 row-cols-lg-6 g-2"
          >
            <div class="col" v-for="inst in instancesFor(s.id)" :key="inst.id">
              <DicomThumbnail :instance="inst" />
            </div>
          </div>
        </div>
      </div>

      <div
        v-if="seriesList.length === 0"
        class="text-center text-secondary py-5"
      >
        No series found for this study.
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from "vue";
import { useRoute } from "vue-router";
import api from "@/api/axios.js";
import DicomThumbnail from "@/components/DicomThumbnail.vue";

const props = defineProps({ id: String });
const route = useRoute();
const studyId = computed(() => props.id || route.params.id);

const study = ref(null);
const seriesList = ref([]);
const instances = ref([]); // all instances for this study
const loading = ref(true);
const error = ref(null);

onMounted(async () => {
  try {
    const [studyRes, seriesRes] = await Promise.all([
      api.get(`/studies/${studyId.value}`),
      api.get("/series/", { params: { study_id: studyId.value, limit: 500 } }),
    ]);
    study.value = studyRes.data;
    seriesList.value = seriesRes.data;

    // Load instances for all series
    const instResults = await Promise.all(
      seriesList.value.map((s) =>
        api.get("/instances", { params: { series_id: s.id, limit: 1000 } }),
      ),
    );
    instances.value = instResults.flatMap((r) => r.data);
  } catch (err) {
    error.value = err.response?.data?.detail || "Failed to load study";
  } finally {
    loading.value = false;
  }
});

function instancesFor(seriesId) {
  return instances.value.filter((i) => i.series_id === seriesId);
}

async function downloadStudy() {
  try {
    const res = await api.get(`/studies/${studyId.value}/download`, {
      responseType: "blob",
    });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    a.download = `study_${studyId.value}.zip`;
    a.click();
    URL.revokeObjectURL(url);
  } catch {
    alert("Failed to download study.");
  }
}
</script>
