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

    <template v-else-if="patient">
      <!-- Patient info card -->
      <div class="card mb-4 shadow-sm">
        <div class="card-body py-4">
          <h2 class="h4 fw-bold mb-3">
            <i class="bi bi-person-circle me-2 text-primary"></i
            >{{ patient.patient_name || "Unknown Patient" }}
          </h2>
          <p class="text-secondary mb-0">
            <span class="me-3"
              ><i class="bi bi-credit-card me-1"></i
              >{{ patient.patient_id }}</span
            >
            <span class="me-3"
              ><i class="bi bi-calendar3 me-1"></i
              >{{ patient.birth_date || "—" }}</span
            >
            <span
              ><i class="bi bi-gender-ambiguous me-1"></i
              >{{ patient.sex || "—" }}</span
            >
          </p>
        </div>
      </div>

      <!-- Patient Notes Card -->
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

      <!-- Studies list -->
      <div class="d-flex justify-content-between align-items-center mb-4">
        <h3 class="h5 fw-bold mb-0">
          <i class="bi bi-folder2-open me-2"></i>Studies
        </h3>
        <span class="badge bg-secondary">{{ studies.length }} studies</span>
      </div>

      <div v-if="studies.length === 0" class="text-center text-secondary py-5">
        No studies found for this patient.
      </div>

      <div
        v-for="study in studies"
        :key="study.id"
        class="card mb-2 border-secondary"
        style="
          cursor: pointer;
          transition:
            transform 0.15s ease,
            box-shadow 0.15s ease;
        "
        @click="$router.push(`/studies/${study.id}`)"
        @mouseover="$event.currentTarget.style.transform = 'translateY(-2px)'"
        @mouseleave="$event.currentTarget.style.transform = 'translateY(0)'"
      >
        <div
          class="card-body d-flex flex-column flex-sm-row justify-content-between align-items-start gap-2 py-3"
        >
          <div>
            <p class="fw-semibold mb-1">
              {{ study.study_description || "No description" }}
            </p>
            <p class="text-secondary small mb-0">
              <span class="me-3"
                ><i class="bi bi-calendar3 me-1"></i
                >{{ study.study_date || "—" }}</span
              >
              <span
                ><i class="bi bi-person-badge me-1"></i
                >{{ study.referring_physician || "—" }}</span
              >
            </p>
          </div>
          <i
            class="bi bi-chevron-right text-secondary flex-shrink-0 align-self-center"
          ></i>
        </div>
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
              placeholder="Add a note about this patient..."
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
import api from "@/api/axios.js";
import { useAuthStore } from "@/stores/auth.js";

const auth = useAuthStore();
const props = defineProps({ id: String });

const patient = ref(null);
const studies = ref([]);
const notes = ref([]);
const loading = ref(true);
const error = ref(null);

// Notes editing state
const showNotesModal = ref(false);
const noteContent = ref("");
const editingNote = ref(null);
const savingNote = ref(false);

const canEditNote = (note) => {
  if (!auth.user) return false;
  return auth.isAdmin || note.created_by_id === auth.user.id;
};

const formatDate = (dateStr) => {
  const date = new Date(dateStr);
  return date.toLocaleString("en-US", {
    year: "numeric",
    month: "short",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit",
  });
};

const openNotesModal = () => {
  noteContent.value = "";
  editingNote.value = null;
  showNotesModal.value = true;
};

const editNote = (note) => {
  noteContent.value = note.content;
  editingNote.value = note;
  showNotesModal.value = true;
};

const closeNotesModal = () => {
  showNotesModal.value = false;
  noteContent.value = "";
  editingNote.value = null;
};

const saveNote = async () => {
  savingNote.value = true;
  try {
    if (editingNote.value) {
      // Update existing note
      const response = await api.put(`/notes/${editingNote.value.id}`, {
        content: noteContent.value,
      });
      // Update the note in the list
      const index = notes.value.findIndex((n) => n.id === editingNote.value.id);
      if (index !== -1) {
        notes.value[index] = response.data;
      }
    } else {
      // Create new note
      const response = await api.post(`/notes/patients/${props.id}/notes`, {
        content: noteContent.value,
      });
      notes.value.unshift(response.data); // Add to beginning
    }
    closeNotesModal();
  } catch (err) {
    alert(err.response?.data?.detail || "Failed to save note");
  } finally {
    savingNote.value = false;
  }
};

const deleteNote = async (noteId) => {
  if (!confirm("Are you sure you want to delete this note?")) {
    return;
  }
  try {
    await api.delete(`/notes/${noteId}`);
    notes.value = notes.value.filter((n) => n.id !== noteId);
  } catch (err) {
    alert(err.response?.data?.detail || "Failed to delete note");
  }
};

const loadNotes = async () => {
  try {
    const response = await api.get(`/notes/patients/${props.id}/notes`);
    notes.value = response.data;
  } catch (err) {
    console.error("Failed to load notes:", err);
  }
};

onMounted(async () => {
  try {
    const [patientRes, studiesRes] = await Promise.all([
      api.get(`/patients/${props.id}`),
      api.get(`/patients/${props.id}/studies`, { params: { limit: 500 } }),
    ]);
    patient.value = patientRes.data;
    studies.value = studiesRes.data;
    // Load notes separately
    await loadNotes();
    studies.value = studiesRes.data;
  } catch (err) {
    error.value = err.response?.data?.detail || "Failed to load patient";
  } finally {
    loading.value = false;
  }
});
</script>
