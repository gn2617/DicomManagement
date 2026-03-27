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

      <!-- Study Notes Card -->
      <div class="card mb-4 shadow-sm">
        <div class="card-body">
          <div class="d-flex justify-content-between align-items-start mb-3">
            <h5 class="mb-0 fw-semibold">
              <i class="bi bi-journal-text me-2 text-info"></i>Notes
              <span class="badge bg-secondary ms-2">{{ notes.length }}</span>
            </h5>
            <button
              v-if="auth.canEdit"
              @click="openNotesModal"
              class="btn btn-sm btn-primary"
            >
              <i class="bi bi-plus-lg me-1"></i>Add Note
            </button>
          </div>

          <!-- Notes list -->
          <div v-if="notes.length === 0" class="text-muted fst-italic">
            <i class="bi bi-info-circle me-1"></i>No notes added yet.
          </div>
          <div v-else class="d-flex flex-column gap-3">
            <div
              v-for="note in notes"
              :key="note.id"
              class="border rounded p-3"
            >
              <div
                class="d-flex justify-content-between align-items-start mb-2"
              >
                <div class="small text-secondary">
                  <i class="bi bi-person-circle me-1"></i
                  >{{ note.created_by_username }}
                  <span class="mx-2">•</span>
                  <i class="bi bi-clock me-1"></i
                  >{{ formatDate(note.created_at) }}
                  <span v-if="note.updated_at" class="fst-italic">
                    (edited {{ formatDate(note.updated_at) }})
                  </span>
                </div>
                <div v-if="canEditNote(note)" class="d-flex gap-1">
                  <button
                    @click="editNote(note)"
                    class="btn btn-sm btn-outline-secondary"
                    title="Edit note"
                  >
                    <i class="bi bi-pencil"></i>
                  </button>
                  <button
                    @click="deleteNote(note.id)"
                    class="btn btn-sm btn-outline-danger"
                    title="Delete note"
                  >
                    <i class="bi bi-trash"></i>
                  </button>
                </div>
              </div>
              <p class="mb-0" style="white-space: pre-wrap">
                {{ note.content }}
              </p>
            </div>
          </div>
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

    <!-- Notes Modal -->
    <div
      v-if="showNotesModal"
      class="modal show d-block"
      tabindex="-1"
      style="background-color: rgba(0, 0, 0, 0.5)"
    >
      <div class="modal-dialog modal-dialog-centered modal-lg">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">
              <i class="bi bi-journal-text me-2"></i
              >{{ editingNote ? "Edit Note" : "Add New Note" }}
            </h5>
            <button
              type="button"
              class="btn-close"
              @click="closeNotesModal"
            ></button>
          </div>
          <div class="modal-body">
            <textarea
              v-model="noteContent"
              class="form-control"
              rows="10"
              maxlength="5000"
              placeholder="Add a note about this study..."
              autofocus
            ></textarea>
            <div class="mt-2 text-end">
              <small class="text-muted"
                >{{ noteContent.length }} / 5000 characters</small
              >
            </div>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-secondary"
              @click="closeNotesModal"
            >
              Cancel
            </button>
            <button
              type="button"
              class="btn btn-primary"
              @click="saveNote"
              :disabled="savingNote || !noteContent.trim()"
            >
              <span
                v-if="savingNote"
                class="spinner-border spinner-border-sm me-1"
              ></span>
              {{ editingNote ? "Save Changes" : "Add Note" }}
            </button>
          </div>
        </div>
      </div>
    </div>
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
