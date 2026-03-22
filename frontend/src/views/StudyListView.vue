<template>
  <div>
    <!-- Page header -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="h4 fw-bold mb-0">
        <i class="bi bi-folder2-open me-2"></i>Study Worklist
      </h2>
      <span class="badge bg-secondary">{{ studies.length }} studies</span>
    </div>

    <!-- Filters -->
    <div class="row g-2 mb-4">
      <div class="col-sm-6 col-md-3">
        <input
          v-model="store.filters.description"
          class="form-control form-control-sm"
          placeholder="Search description…"
          @input="debouncedFetch"
        />
      </div>
      <div class="col-sm-6 col-md-3">
        <input
          v-model="store.filters.modality"
          class="form-control form-control-sm"
          placeholder="Modality (CT, MR, DX…)"
          @input="debouncedFetch"
        />
      </div>
      <div class="col-sm-6 col-md-2">
        <input
          v-model="store.filters.date_from"
          type="date"
          class="form-control form-control-sm"
          title="From date"
          @change="store.fetchStudies()"
        />
      </div>
      <div class="col-sm-6 col-md-2">
        <input
          v-model="store.filters.date_to"
          type="date"
          class="form-control form-control-sm"
          title="To date"
          @change="store.fetchStudies()"
        />
      </div>
      <div class="col-md-2">
        <button
          class="btn btn-outline-secondary btn-sm w-100"
          @click="clearFilters"
        >
          <i class="bi bi-x-circle me-1"></i>Clear
        </button>
      </div>
    </div>

    <!-- Loading -->
    <div v-if="store.loading" class="text-center py-5 text-secondary">
      <span class="spinner-border me-2" role="status"></span>Loading…
    </div>
    <div v-else-if="store.error" class="alert alert-danger" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ store.error }}
    </div>

    <!-- Table -->
    <div v-else>
      <StudyTable
        :studies="studies"
        @select="goToStudy"
        @delete="handleDelete"
      />
    </div>

    <!-- Pagination -->
    <div class="d-flex align-items-center justify-content-between mt-4">
      <button
        class="btn btn-outline-secondary btn-sm"
        :disabled="store.filters.skip === 0"
        @click="prevPage"
      >
        <i class="bi bi-chevron-left me-1"></i>Previous
      </button>
      <span class="text-secondary small">Page {{ currentPage }}</span>
      <button
        class="btn btn-outline-secondary btn-sm"
        :disabled="studies.length < store.filters.limit"
        @click="nextPage"
      >
        Next<i class="bi bi-chevron-right ms-1"></i>
      </button>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { useStudiesStore } from "@/stores/studies.js";
import { useAuthStore } from "@/stores/auth.js";
import StudyTable from "@/components/StudyTable.vue";

const store = useStudiesStore();
const auth = useAuthStore();
const router = useRouter();

const studies = computed(() => store.studies);
const currentPage = computed(
  () => Math.floor(store.filters.skip / store.filters.limit) + 1,
);

onMounted(() => store.fetchStudies());

let debounceTimer = null;
function debouncedFetch() {
  clearTimeout(debounceTimer);
  debounceTimer = setTimeout(() => {
    store.filters.skip = 0;
    store.fetchStudies();
  }, 400);
}

function clearFilters() {
  store.filters.description = "";
  store.filters.modality = "";
  store.filters.date_from = "";
  store.filters.date_to = "";
  store.filters.skip = 0;
  store.fetchStudies();
}

function goToStudy(study) {
  router.push({ name: "StudyDetail", params: { id: study.id } });
}

async function handleDelete(study) {
  if (
    !confirm(
      `Soft-delete study "${study.study_description || study.study_instance_uid}"?`,
    )
  )
    return;
  await store.softDeleteStudy(study.id);
}

function prevPage() {
  store.filters.skip = Math.max(0, store.filters.skip - store.filters.limit);
  store.fetchStudies();
}

function nextPage() {
  store.filters.skip += store.filters.limit;
  store.fetchStudies();
}
</script>
