import { defineStore } from "pinia";
import { ref } from "vue";
import api from "@/api/axios.js";

export const useStudiesStore = defineStore("studies", () => {
  const studies = ref([]);
  const total = ref(0);
  const loading = ref(false);
  const error = ref(null);

  // Active filters
  const filters = ref({
    description: "",
    modality: "",
    date_from: "",
    date_to: "",
    patient_id: null,
    skip: 0,
    limit: 50,
  });

  async function fetchStudies() {
    loading.value = true;
    error.value = null;
    try {
      const params = {};
      if (filters.value.description)
        params.description = filters.value.description;
      if (filters.value.modality) params.modality = filters.value.modality;
      if (filters.value.date_from) params.date_from = filters.value.date_from;
      if (filters.value.date_to) params.date_to = filters.value.date_to;
      if (filters.value.patient_id)
        params.patient_id = filters.value.patient_id;
      params.skip = filters.value.skip;
      params.limit = filters.value.limit;

      const res = await api.get("/studies/", { params });
      studies.value = res.data;
      total.value = res.data.length;
    } catch (err) {
      error.value = err.response?.data?.detail || "Failed to load studies";
    } finally {
      loading.value = false;
    }
  }

  async function fetchStudy(id) {
    const res = await api.get(`/studies/${id}`);
    return res.data;
  }

  async function updateStudy(id, data) {
    const res = await api.put(`/studies/${id}`, data);
    return res.data;
  }

  async function softDeleteStudy(id) {
    await api.delete(`/studies/${id}`);
    studies.value = studies.value.filter((s) => s.id !== id);
  }

  async function hardDeleteStudy(id) {
    await api.delete(`/studies/${id}/hard`);
    studies.value = studies.value.filter((s) => s.id !== id);
  }

  return {
    studies,
    total,
    loading,
    error,
    filters,
    fetchStudies,
    fetchStudy,
    updateStudy,
    softDeleteStudy,
    hardDeleteStudy,
  };
});
