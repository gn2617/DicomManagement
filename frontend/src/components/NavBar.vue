<template>
  <nav
    class="navbar navbar-expand-md navbar-dark bg-dark border-bottom border-secondary sticky-top"
  >
    <div class="container-fluid">
      <!-- Brand -->
      <span class="navbar-brand fw-bold">
        <i class="bi bi-hospital me-2"></i>DICOM Manager
      </span>

      <!-- Toggler for mobile -->
      <button
        class="navbar-toggler"
        type="button"
        data-bs-toggle="collapse"
        data-bs-target="#mainNav"
        aria-controls="mainNav"
        aria-expanded="false"
        aria-label="Toggle navigation"
      >
        <span class="navbar-toggler-icon"></span>
      </button>

      <!-- Links -->
      <div class="collapse navbar-collapse" id="mainNav">
        <ul class="navbar-nav me-auto mb-2 mb-md-0">
          <li class="nav-item">
            <router-link to="/studies" class="nav-link" active-class="active"
              >Studies</router-link
            >
          </li>
          <li class="nav-item">
            <router-link to="/patients" class="nav-link" active-class="active"
              >Patients</router-link
            >
          </li>
          <li v-if="auth.isAdmin" class="nav-item">
            <router-link to="/admin" class="nav-link" active-class="active"
              >Users</router-link
            >
          </li>
        </ul>

        <!-- User info -->
        <div class="d-flex align-items-center gap-2">
          <span :class="roleBadgeClass">{{ auth.role }}</span>
          <span class="text-secondary small">{{ auth.user?.username }}</span>
          <button class="btn btn-outline-danger btn-sm" @click="handleLogout">
            <i class="bi bi-box-arrow-right me-1"></i>Logout
          </button>
        </div>
      </div>
    </div>
  </nav>
</template>

<script setup>
import { useAuthStore } from "@/stores/auth.js";
import { useRouter } from "vue-router";
import { computed } from "vue";

const auth = useAuthStore();
const router = useRouter();

const roleBadgeClass = computed(() => {
  const badgeMap = {
    admin: "badge bg-warning text-dark",
    radiologist: "badge bg-primary",
    technician: "badge bg-success",
    referring_physician: "badge bg-info text-dark",
    viewer: "badge bg-secondary",
  };
  return badgeMap[auth.role] ?? "badge bg-secondary";
});

function handleLogout() {
  auth.logout();
  router.push("/login");
}
</script>
