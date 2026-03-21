<template>
  <!-- Bootstrap-style modal overlay -->
  <div
    class="modal d-block"
    tabindex="-1"
    style="background: rgba(0,0,0,0.7);"
    @click.self="$emit('cancel')"
  >
    <div class="modal-dialog modal-dialog-centered">
      <div class="modal-content">
        <div class="modal-header">
          <h5 class="modal-title">{{ user?.id ? 'Edit User' : 'Create User' }}</h5>
          <button type="button" class="btn-close" @click="$emit('cancel')" aria-label="Close"></button>
        </div>

        <form @submit.prevent="handleSave">
          <div class="modal-body">
            <div class="mb-3">
              <label class="form-label">Username</label>
              <input v-model="form.username" type="text" class="form-control" required />
            </div>

            <div class="mb-3">
              <label class="form-label">Email</label>
              <input v-model="form.email" type="email" class="form-control" required />
            </div>

            <div class="mb-3">
              <label class="form-label">Role</label>
              <select v-model="form.role" class="form-select">
                <option value="admin">Admin</option>
                <option value="radiologist">Radiologist</option>
                <option value="technician">Technician</option>
                <option value="referring_physician">Referring Physician</option>
                <option value="viewer">Viewer</option>
              </select>
            </div>

            <div class="mb-3">
              <label class="form-label">
                {{ user?.id ? 'New Password (leave blank to keep)' : 'Password' }}
              </label>
              <input
                v-model="form.password"
                type="password"
                class="form-control"
                :required="!user?.id"
              />
            </div>

            <div class="form-check">
              <input
                v-model="form.is_active"
                type="checkbox"
                class="form-check-input"
                id="isActiveCheck"
              />
              <label class="form-check-label" for="isActiveCheck">Active</label>
            </div>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn btn-secondary" @click="$emit('cancel')">Cancel</button>
            <button type="submit" class="btn btn-primary">
              <i class="bi bi-check-lg me-1"></i>Save
            </button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  user: { type: Object, default: null },
})
const emit = defineEmits(['save', 'cancel'])

const form = ref({
  username: '',
  email: '',
  role: 'viewer',
  password: '',
  is_active: true,
})

watch(
  () => props.user,
  (u) => {
    if (u) {
      form.value = {
        id: u.id,
        username: u.username,
        email: u.email,
        role: u.role,
        password: '',
        is_active: u.is_active,
      }
    } else {
      form.value = { username: '', email: '', role: 'viewer', password: '', is_active: true }
    }
  },
  { immediate: true }
)

function handleSave() {
  const payload = { ...form.value }
  if (!payload.password) delete payload.password  // don't send empty password on edit
  emit('save', payload)
}
</script>


