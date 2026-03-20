<template>
  <div class="admin-view">
    <div class="page-header">
      <h2>User Management</h2>
      <button class="btn-primary" @click="openCreateModal">+ New User</button>
    </div>

    <div v-if="loading" class="state-msg">Loading users…</div>
    <div v-else-if="error" class="state-msg error">{{ error }}</div>

    <table v-else class="users-table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Username</th>
          <th>Email</th>
          <th>Role</th>
          <th>Active</th>
          <th>Created</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="u in users" :key="u.id">
          <td>{{ u.id }}</td>
          <td>{{ u.username }}</td>
          <td>{{ u.email }}</td>
          <td><span class="role-badge" :class="u.role">{{ u.role }}</span></td>
          <td>
            <span :class="u.is_active ? 'active' : 'inactive'">
              {{ u.is_active ? 'Yes' : 'No' }}
            </span>
          </td>
          <td>{{ formatDate(u.created_at) }}</td>
          <td class="actions">
            <button class="btn-sm" @click="openEditModal(u)">Edit</button>
            <button
              class="btn-sm danger"
              @click="deleteUser(u)"
              :disabled="u.id === currentUser.id"
            >
              Delete
            </button>
          </td>
        </tr>
      </tbody>
    </table>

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
import { ref, onMounted } from 'vue'
import api from '@/api/axios.js'
import { useAuthStore } from '@/stores/auth.js'
import UserForm from '@/components/UserForm.vue'

const auth = useAuthStore()
const currentUser = auth.user

const users = ref([])
const loading = ref(true)
const error = ref(null)
const showModal = ref(false)
const editingUser = ref(null)

onMounted(fetchUsers)

async function fetchUsers() {
  loading.value = true
  error.value = null
  try {
    const res = await api.get('/users/')
    users.value = res.data
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to load users'
  } finally {
    loading.value = false
  }
}

function openCreateModal() {
  editingUser.value = null
  showModal.value = true
}

function openEditModal(user) {
  editingUser.value = { ...user }
  showModal.value = true
}

async function saveUser(data) {
  try {
    if (data.id) {
      await api.put(`/users/${data.id}`, data)
    } else {
      await api.post('/users/', data)
    }
    showModal.value = false
    await fetchUsers()
  } catch (err) {
    alert(err.response?.data?.detail || 'Save failed')
  }
}

async function deleteUser(user) {
  if (!confirm(`Delete user "${user.username}"? This cannot be undone.`)) return
  try {
    await api.delete(`/users/${user.id}`)
    await fetchUsers()
  } catch (err) {
    alert(err.response?.data?.detail || 'Delete failed')
  }
}

function formatDate(dt) {
  if (!dt) return '—'
  return new Date(dt).toLocaleDateString()
}
</script>

<style scoped>
.admin-view {
  display: flex;
  flex-direction: column;
  gap: 1.5rem;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.page-header h2 {
  font-size: 1.5rem;
  font-weight: 700;
}

.btn-primary {
  padding: 0.55rem 1.1rem;
  background: #3182ce;
  color: white;
  border: none;
  border-radius: 7px;
  font-weight: 600;
  transition: background 0.2s;
}

.btn-primary:hover {
  background: #2b6cb0;
}

.users-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 0.875rem;
}

.users-table th,
.users-table td {
  padding: 0.75rem 1rem;
  text-align: left;
  border-bottom: 1px solid #2d3748;
}

.users-table th {
  color: #718096;
  font-weight: 600;
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.users-table tbody tr:hover {
  background: #1a2035;
}

.role-badge {
  padding: 0.2rem 0.5rem;
  border-radius: 4px;
  font-size: 0.75rem;
  font-weight: 600;
}

.role-badge.admin          { background: #744210; color: #fbd38d; }
.role-badge.radiologist    { background: #1a365d; color: #90cdf4; }
.role-badge.technician     { background: #1c4532; color: #9ae6b4; }
.role-badge.referring_physician { background: #44337a; color: #d6bcfa; }
.role-badge.viewer         { background: #2d3748; color: #e2e8f0; }

.active   { color: #68d391; }
.inactive { color: #fc8181; }

.actions {
  display: flex;
  gap: 0.5rem;
}

.btn-sm {
  padding: 0.3rem 0.65rem;
  background: #2d3748;
  color: #e2e8f0;
  border: 1px solid #4a5568;
  border-radius: 5px;
  font-size: 0.8rem;
  transition: background 0.2s;
}

.btn-sm:hover:not(:disabled) {
  background: #4a5568;
}

.btn-sm.danger { color: #fc8181; }
.btn-sm.danger:hover:not(:disabled) { background: #742a2a; border-color: #fc8181; }
.btn-sm:disabled { opacity: 0.4; cursor: not-allowed; }

.state-msg { color: #718096; text-align: center; padding: 2rem; }
.state-msg.error { color: #fc8181; }
</style>
