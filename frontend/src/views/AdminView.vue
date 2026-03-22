<template>
  <div>
    <!-- Page header -->
    <div class="d-flex justify-content-between align-items-center mb-4">
      <h2 class="h4 fw-bold mb-0">
        <i class="bi bi-people me-2"></i>User Management
      </h2>
      <button class="btn btn-primary btn-sm" @click="openCreateModal">
        <i class="bi bi-person-plus-fill me-1"></i>New User
      </button>
    </div>

    <div v-if="loading" class="text-center py-5 text-secondary">
      <span class="spinner-border spinner-border-sm me-2" role="status"></span
      >Loading users…
    </div>
    <div v-else-if="error" class="alert alert-danger" role="alert">
      <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ error }}
    </div>

    <div v-else class="table-responsive">
      <table class="table table-hover table-sm align-middle">
        <thead class="table-dark">
          <tr>
            <th class="text-uppercase small fw-semibold text-secondary">ID</th>
            <th class="text-uppercase small fw-semibold text-secondary">
              Username
            </th>
            <th class="text-uppercase small fw-semibold text-secondary">
              Email
            </th>
            <th class="text-uppercase small fw-semibold text-secondary">
              Role
            </th>
            <th class="text-uppercase small fw-semibold text-secondary">
              Active
            </th>
            <th class="text-uppercase small fw-semibold text-secondary">
              Created
            </th>
            <th class="text-uppercase small fw-semibold text-secondary">
              Actions
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in users" :key="u.id">
            <td class="text-secondary small">{{ u.id }}</td>
            <td class="fw-semibold">{{ u.username }}</td>
            <td>{{ u.email }}</td>
            <td>
              <span :class="roleBadgeClass(u.role)">{{ u.role }}</span>
            </td>
            <td>
              <span
                :class="u.is_active ? 'badge bg-success' : 'badge bg-danger'"
              >
                {{ u.is_active ? "Active" : "Inactive" }}
              </span>
            </td>
            <td class="text-secondary small">{{ formatDate(u.created_at) }}</td>
            <td>
              <div class="d-flex gap-1">
                <button
                  class="btn btn-outline-secondary btn-sm"
                  @click="openEditModal(u)"
                >
                  <i class="bi bi-pencil"></i>
                </button>
                <button
                  class="btn btn-outline-danger btn-sm"
                  @click="deleteUser(u)"
                  :disabled="u.id === currentUser.id"
                >
                  <i class="bi bi-trash"></i>
                </button>
              </div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Create / Edit Modal -->
    <UserForm
      v-if="showModal"
      :user="editingUser"
      @save="saveUser"
      @cancel="showModal = false"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import api from "@/api/axios.js";
import { useAuthStore } from "@/stores/auth.js";
import UserForm from "@/components/UserForm.vue";

const auth = useAuthStore();
const currentUser = auth.user;

const users = ref([]);
const loading = ref(true);
const error = ref(null);
const showModal = ref(false);
const editingUser = ref(null);

onMounted(fetchUsers);

async function fetchUsers() {
  loading.value = true;
  error.value = null;
  try {
    const res = await api.get("/users/");
    users.value = res.data;
  } catch (err) {
    error.value = err.response?.data?.detail || "Failed to load users";
  } finally {
    loading.value = false;
  }
}

function openCreateModal() {
  editingUser.value = null;
  showModal.value = true;
}

function openEditModal(user) {
  editingUser.value = { ...user };
  showModal.value = true;
}

async function saveUser(data) {
  try {
    if (data.id) {
      await api.put(`/users/${data.id}`, data);
    } else {
      await api.post("/users/", data);
    }
    showModal.value = false;
    await fetchUsers();
  } catch (err) {
    alert(err.response?.data?.detail || "Save failed");
  }
}

async function deleteUser(user) {
  if (!confirm(`Delete user "${user.username}"? This cannot be undone.`))
    return;
  try {
    await api.delete(`/users/${user.id}`);
    await fetchUsers();
  } catch (err) {
    alert(err.response?.data?.detail || "Delete failed");
  }
}

function formatDate(dt) {
  if (!dt) return "—";
  return new Date(dt).toLocaleDateString();
}

const roleBadgeMap = {
  admin: "badge bg-warning text-dark text-uppercase",
  radiologist: "badge bg-primary text-uppercase",
  technician: "badge bg-success text-uppercase",
  referring_physician: "badge bg-info text-dark text-uppercase",
  viewer: "badge bg-secondary text-uppercase",
};

function roleBadgeClass(role) {
  return roleBadgeMap[role] ?? "badge bg-secondary text-uppercase";
}
</script>
