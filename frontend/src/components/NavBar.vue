<template>
  <nav class="navbar navbar-expand-md navbar-dark bg-dark border-bottom border-secondary sticky-top">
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
            <router-link to="/studies" class="nav-link" active-class="active">Studies</router-link>
          </li>
          <li v-if="auth.isAdmin" class="nav-item">
            <router-link to="/admin" class="nav-link" active-class="active">Users</router-link>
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
import { useAuthStore } from '@/stores/auth.js'
import { useRouter } from 'vue-router'

const auth = useAuthStore()
const router = useRouter()

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.navbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 2rem;
  height: 60px;
  background: #1a202c;
  border-bottom: 1px solid #2d3748;
  gap: 1rem;
  position: sticky;
  top: 0;
  z-index: 100;
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-weight: 700;
  font-size: 1rem;
  white-space: nowrap;
}

.logo { font-size: 1.4rem; }

.nav-links {
  display: flex;
  gap: 0.25rem;
}

.nav-links a {
  padding: 0.4rem 0.85rem;
  border-radius: 6px;
  font-size: 0.875rem;
  color: #a0aec0;
  transition: color 0.2s, background 0.2s;
}

.nav-links a:hover,
.nav-links a.active {
  color: #e2e8f0;
  background: #2d3748;
}

.nav-user {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  font-size: 0.875rem;
}

.username { color: #a0aec0; }

.role-chip {
  padding: 0.2rem 0.55rem;
  border-radius: 4px;
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.role-chip.admin          { background: #744210; color: #fbd38d; }
.role-chip.radiologist    { background: #1a365d; color: #90cdf4; }
.role-chip.technician     { background: #1c4532; color: #9ae6b4; }
.role-chip.referring_physician { background: #44337a; color: #d6bcfa; }
.role-chip.viewer         { background: #2d3748; color: #e2e8f0; }

.btn-logout {
  padding: 0.35rem 0.75rem;
  background: transparent;
  border: 1px solid #4a5568;
  border-radius: 6px;
  color: #a0aec0;
  font-size: 0.8rem;
  transition: all 0.2s;
}

.btn-logout:hover {
  background: #742a2a;
  border-color: #fc8181;
  color: #fc8181;
}
</style>
