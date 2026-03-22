<template>
  <div
    class="card h-100 border-secondary"
    style="
      cursor: pointer;
      transition:
        transform 0.15s ease,
        box-shadow 0.15s ease;
    "
    :title="tooltipText"
    @click="downloadInstance"
    @mouseover="
      $event.currentTarget.style.transform = 'translateY(-3px)';
      $event.currentTarget.style.boxShadow = '0 4px 8px rgba(0,0,0,0.3)';
    "
    @mouseleave="
      $event.currentTarget.style.transform = 'translateY(0)';
      $event.currentTarget.style.boxShadow = '';
    "
  >
    <!-- Thumbnail -->
    <div class="ratio ratio-1x1 bg-black">
      <img
        v-if="instance.thumbnail_path && !imgError"
        :src="`/api/instances/${instance.id}/thumbnail`"
        :alt="`Instance ${instance.instance_number}`"
        loading="lazy"
        class="object-fit-contain w-100 h-100"
        @error="imgError = true"
      />
      <div
        v-else
        class="d-flex flex-column align-items-center justify-content-center text-secondary"
      >
        <i class="bi bi-file-earmark-medical fs-2"></i>
        <small class="mt-1" style="font-size: 0.65rem">No preview</small>
      </div>
    </div>

    <!-- Footer -->
    <div
      class="card-footer d-flex justify-content-between align-items-center py-1 px-2"
    >
      <span class="small fw-semibold text-secondary"
        >#{{ instance.instance_number ?? "?" }}</span
      >
      <i class="bi bi-download small text-secondary"></i>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from "vue";
import api from "@/api/axios.js";

const props = defineProps({
  instance: {
    type: Object,
    required: true,
  },
});

const imgError = ref(false);

const tooltipText = computed(() => {
  const i = props.instance;
  return `Instance #${i.instance_number ?? "?"} | ${i.rows ?? "?"}×${i.columns ?? "?"} — Click to download .dcm`;
});

async function downloadInstance() {
  try {
    const res = await api.get(`/instances/${props.instance.id}/download`, {
      responseType: "blob",
    });
    const url = URL.createObjectURL(res.data);
    const a = document.createElement("a");
    a.href = url;
    // Suggest filename so user sees it before saving
    a.download = `instance_${props.instance.sop_instance_uid || props.instance.id}.dcm`;
    a.click();
    URL.revokeObjectURL(url);
  } catch {
    alert("Failed to download DICOM file.");
  }
}
</script>
