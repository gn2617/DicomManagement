<template>
  <div>
    <div class="d-flex align-items-center justify-content-between mb-4">
      <h2 class="h5 fw-bold mb-0"><i class="bi bi-people me-2"></i>Patients</h2>
      <div class="d-flex align-items-center gap-2">
        <span class="badge bg-secondary">{{ patients.length }} results</span>
        <button
          v-if="auth.canEdit"
          class="btn btn-primary btn-sm"
          @click="openAddModal"
        >
          <i class="bi bi-person-plus me-1"></i>Add Patient
        </button>
      </div>
    </div>

    <!-- Search filters -->
    <div class="row g-2 mb-4">
      <div class="col-sm-6 col-md-4">
        <input
          v-model="filters.name"
          class="form-control form-control-sm"
          placeholder="Search by name…"
          @input="debouncedFetch"
        />
      </div>
      <div class="col-sm-6 col-md-4">
        <input
          v-model="filters.patient_id"
          class="form-control form-control-sm"
          placeholder="Search by patient ID…"
          @input="debouncedFetch"
        />
      </div>
      <div class="col-md-4 d-flex gap-2">
        <button class="btn btn-outline-secondary btn-sm" @click="clearFilters">
          <i class="bi bi-x-circle me-1"></i>Clear
        </button>
      </div>
    </div>

    <!-- Loading / Error -->
    <div v-if="loading" class="text-center py-5 text-secondary">
      <span class="spinner-border me-2" role="status"></span>Loading…
    </div>
    <div v-else-if="error" class="alert alert-danger" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
    </div>

    <!-- Patient list -->
    <template v-else>
      <div v-if="patients.length === 0" class="text-center text-secondary py-5">
        No patients found.
      </div>

      <div
        v-for="patient in patients"
        :key="patient.id"
        class="card mb-2 border-secondary"
        style="
          cursor: pointer;
          transition:
            transform 0.15s ease,
            box-shadow 0.15s ease;
        "
        @click="$router.push(`/patients/${patient.id}`)"
        @mouseover="$event.currentTarget.style.transform = 'translateY(-2px)'"
        @mouseleave="$event.currentTarget.style.transform = 'translateY(0)'"
      >
        <div
          class="card-body d-flex flex-column flex-sm-row justify-content-between align-items-start gap-2 py-3"
        >
          <div>
            <p class="fw-semibold mb-1">
              <i class="bi bi-person-circle me-1 text-secondary"></i>
              {{ patient.patient_name || "Unknown Patient" }}
            </p>
            <p class="text-secondary small mb-0">
              <span class="me-3"
                ><i class="bi bi-credit-card me-1"></i
                >{{ patient.patient_id || "—" }}</span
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
          <i
            class="bi bi-chevron-right text-secondary flex-shrink-0 align-self-center"
          ></i>
        </div>
      </div>

      <!-- Pagination -->
      <div class="d-flex align-items-center justify-content-between mt-4">
        <button
          class="btn btn-outline-secondary btn-sm"
          :disabled="filters.skip === 0"
          @click="prevPage"
        >
          <i class="bi bi-chevron-left me-1"></i>Previous
        </button>
        <span class="text-secondary small">Page {{ currentPage }}</span>
        <button
          class="btn btn-outline-secondary btn-sm"
          :disabled="patients.length < filters.limit"
          @click="nextPage"
        >
          Next<i class="bi bi-chevron-right ms-1"></i>
        </button>
      </div>
    </template>
  </div>

  <!-- Add Patient Modal -->
  <div
    class="modal fade"
    id="addPatientModal"
    tabindex="-1"
    aria-labelledby="addPatientModalLabel"
    aria-hidden="true"
    ref="modalEl"
  >
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title" id="addPatientModalLabel">
            <i class="bi bi-person-plus me-2"></i>Add Patient
          </h5>
          <button
            type="button"
            class="btn-close"
            @click="closeModal"
            aria-label="Close"
          ></button>
        </div>
        <form @submit.prevent="submitNewPatient">
          <div class="modal-body">
            <div v-if="modalError" class="alert alert-danger py-2" role="alert">
              <i class="bi bi-exclamation-triangle-fill me-2"></i
              >{{ modalError }}
            </div>
            <div class="mb-3">
              <label for="newPatientId" class="form-label fw-semibold">
                Patient ID <span class="text-danger">*</span>
              </label>
              <input
                id="newPatientId"
                v-model="newPatient.patient_id"
                type="text"
                class="form-control"
                placeholder="e.g. PAT-00123"
                required
              />
            </div>
            <div class="mb-3">
              <label for="newPatientName" class="form-label fw-semibold"
                >Patient Name</label
              >
              <input
                id="newPatientName"
                v-model="newPatient.patient_name"
                type="text"
                class="form-control"
                placeholder="Last^First^Middle"
              />
            </div>
            <div class="row g-3">
              <div class="col-sm-6">
                <label for="newBirthDate" class="form-label fw-semibold"
                  >Birth Date</label
                >
                <input
                  id="newBirthDate"
                  v-model="newPatient.birth_date"
                  type="date"
                  class="form-control"
                />
              </div>
              <div class="col-sm-6">
                <label for="newSex" class="form-label fw-semibold">Sex</label>
                <select
                  id="newSex"
                  v-model="newPatient.sex"
                  class="form-select"
                >
                  <option value="">— Select —</option>
                  <option value="M">Male</option>
                  <option value="F">Female</option>
                  <option value="O">Other</option>
                </select>
              </div>
            </div>
          </div>
          <div class="modal-footer">
            <button
              type="button"
              class="btn btn-outline-secondary"
              @click="closeModal"
            >
              Cancel
            </button>
            <button
              type="submit"
              class="btn btn-primary"
              :disabled="modalLoading"
            >
              <span
                v-if="modalLoading"
                class="spinner-border spinner-border-sm me-1"
                role="status"
              ></span>
              Save Patient
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from "vue";
import { Modal } from "bootstrap";
import api from "@/api/axios.js";
import { useAuthStore } from "@/stores/auth.js";

const auth = useAuthStore();

const patients = ref([]);
const loading = ref(false);
const error = ref(null);

const filters = ref({
  name: "",
  patient_id: "",
  skip: 0,
  limit: 50,
});

const currentPage = computed(
  () => Math.floor(filters.value.skip / filters.value.limit) + 1,
);

async function fetchPatients() {
  loading.value = true;
  error.value = null;
  try {
    const params = { skip: filters.value.skip, limit: filters.value.limit };
    if (filters.value.name) params.name = filters.value.name;
    if (filters.value.patient_id) params.patient_id = filters.value.patient_id;
    const res = await api.get("/patients/", { params });
    patients.value = res.data;
  } catch (err) {
    error.value = err.response?.data?.detail || "Failed to load patients";
  } finally {
    loading.value = false;
  }
}

let debounceTimer = null;
function debouncedFetch() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    filters.value.skip = 0;
    fetchPatients();
  }, 400);
}

function clearFilters() {
  filters.value.name = "";
  filters.value.patient_id = "";
  filters.value.skip = 0;
  fetchPatients();
}

function prevPage() {
  filters.value.skip = Math.max(0, filters.value.skip - filters.value.limit);
  fetchPatients();
}

function nextPage() {
  filters.value.skip += filters.value.limit;
  fetchPatients();
}

// ── Add Patient Modal ────────────────────────────────────────────────────
const modalEl = ref(null);
let bsModal = null;
const modalLoading = ref(false);
const modalError = ref(null);
const newPatient = ref({
  patient_id: "",
  patient_name: "",
  birth_date: "",
  sex: "",
});

function openAddModal() {
  modalError.value = null;
  newPatient.value = {
    patient_id: "",
    patient_name: "",
    birth_date: "",
    sex: "",
  };
  if (!bsModal) bsModal = new Modal(modalEl.value);
  bsModal.show();
}

function closeModal() {
  bsModal?.hide();
}

async function submitNewPatient() {
  modalLoading.value = true;
  modalError.value = null;
  try {
    const payload = { patient_id: newPatient.value.patient_id };
    if (newPatient.value.patient_name)
      payload.patient_name = newPatient.value.patient_name;
    if (newPatient.value.birth_date)
      payload.birth_date = newPatient.value.birth_date;
    if (newPatient.value.sex) payload.sex = newPatient.value.sex;
    await api.post("/patients/", payload);
    closeModal();
    filters.value.skip = 0;
    fetchPatients();
  } catch (err) {
    modalError.value = err.response?.data?.detail || "Failed to create patient";
  } finally {
    modalLoading.value = false;
  }
}

onMounted(fetchPatients);
</script>
