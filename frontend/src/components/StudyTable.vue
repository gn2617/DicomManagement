<template>
  <div class="table-responsive">
    <table class="table table-hover table-sm align-middle mb-0">
      <thead class="table-dark">
        <tr>
          <th class="text-uppercase small fw-semibold text-secondary">
            Patient
          </th>
          <th class="text-uppercase small fw-semibold text-secondary">
            Description
          </th>
          <th class="text-uppercase small fw-semibold text-secondary">Date</th>
          <th class="text-uppercase small fw-semibold text-secondary">
            Accession
          </th>
          <th class="text-uppercase small fw-semibold text-secondary">
            Physician
          </th>
          <th class="text-uppercase small fw-semibold text-secondary">
            Actions
          </th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="study in studies"
          :key="study.id"
          class="align-middle"
          style="cursor: pointer; transition: background-color 0.15s ease"
          @click="$emit('select', study)"
        >
          <td @click.stop>
            <div v-if="study.patient" class="d-flex align-items-center gap-2">
              <router-link
                :to="`/patients/${study.patient.id}`"
                class="text-decoration-none text-primary"
              >
                {{ study.patient.patient_name || study.patient.patient_id }}
              </router-link>
            </div>
            <div
              v-else
              class="d-flex align-items-center gap-2"
              data-bs-toggle="tooltip"
              data-bs-placement="top"
              :title="
                study.patient_id
                  ? 'Patient data not available'
                  : 'No patient assigned to this study'
              "
            >
              <i class="bi bi-exclamation-triangle-fill text-warning"></i>
              <span class="text-secondary">
                {{
                  study.patient_id ? `ID: ${study.patient_id}` : "No Patient"
                }}
              </span>
            </div>
          </td>
          <td>{{ study.study_description || "No description" }}</td>
          <td>{{ study.study_date || "—" }}</td>
          <td>{{ study.accession_number || "—" }}</td>
          <td>{{ study.referring_physician || "—" }}</td>
          <td @click.stop>
            <button
              v-if="canDelete"
              class="btn btn-outline-danger btn-sm"
              @click="$emit('delete', study)"
            >
              <i class="bi bi-trash"></i>
            </button>
          </td>
        </tr>
        <tr v-if="studies.length === 0">
          <td colspan="6" class="text-center text-secondary py-4">
            No studies found.
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
import { onMounted } from "vue";
import { useAuthStore } from "@/stores/auth.js";

defineProps({
  studies: {
    type: Array,
    default: () => [],
  },
});
defineEmits(["select", "delete"]);

const auth = useAuthStore();
const canDelete = auth.canDelete;

// Initialize Bootstrap tooltips
onMounted(() => {
  if (typeof window !== "undefined" && window.bootstrap) {
    const tooltipTriggerList = document.querySelectorAll(
      '[data-bs-toggle="tooltip"]',
    );
    [...tooltipTriggerList].map(
      (tooltipTriggerEl) => new window.bootstrap.Tooltip(tooltipTriggerEl),
    );
  }
});
</script>
