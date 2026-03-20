<template>
  <div class="modal-overlay" @click.self="$emit('cancel')">
    <div class="modal">
      <h3>{{ user?.id ? 'Edit User' : 'Create User' }}</h3>

      <form @submit.prevent="handleSave" class="form">
        <div class="field">
          <label>Username</label>
          <input v-model="form.username" type="text" required />
        </div>

        <div class="field">
          <label>Email</label>
          <input v-model="form.email" type="email" required />
        </div>

        <div class="field">
          <label>Role</label>
          <select v-model="form.role">
            <option value="admin">Admin</option>
            <option value="radiologist">Radiologist</option>
            <option value="technician">Technician</option>
            <option value="referring_physician">Referring Physician</option>
            <option value="viewer">Viewer</option>
          </select>
        </div>

        <div class="field">
          <label>{{ user?.id ? 'New Password (leave blank to keep)' : 'Password' }}</label>
          <input
            v-model="form.password"
            type="password"
            :required="!user?.id"
          />
        </div>

        <div class="field checkbox-field">
          <label>
            <input v-model="form.is_active" type="checkbox" />
            Active
          </label>
        </div>

        <div class="modal-actions">
          <button type="button" class="btn-cancel" @click="$emit('cancel')">Cancel</button>
          <button type="submit" class="btn-save">Save</button>
        </div>
      </form>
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

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 200;
}

.modal {
  background: #1e2433;
  border: 1px solid #2d3748;
  border-radius: 12px;
  padding: 2rem;
  width: 100%;
  max-width: 420px;
}

.modal h3 {
  font-size: 1.1rem;
  font-weight: 700;
  margin-bottom: 1.5rem;
}

.form {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.field label {
  display: block;
  font-size: 0.8rem;
  color: #a0aec0;
  margin-bottom: 0.35rem;
}

.field input,
.field select {
  width: 100%;
  padding: 0.55rem 0.8rem;
  background: #0f1117;
  border: 1px solid #2d3748;
  border-radius: 7px;
  color: #e2e8f0;
  font-size: 0.9rem;
  outline: none;
}

.field input:focus,
.field select:focus {
  border-color: #4299e1;
}

.checkbox-field label {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  cursor: pointer;
  font-size: 0.9rem;
  color: #e2e8f0;
  margin: 0;
}

.checkbox-field input[type='checkbox'] {
  width: auto;
}

.modal-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 0.5rem;
}

.btn-cancel {
  padding: 0.55rem 1.1rem;
  background: #2d3748;
  color: #e2e8f0;
  border: 1px solid #4a5568;
  border-radius: 7px;
  font-size: 0.875rem;
}

.btn-cancel:hover { background: #4a5568; }

.btn-save {
  padding: 0.55rem 1.1rem;
  background: #3182ce;
  color: white;
  border: none;
  border-radius: 7px;
  font-size: 0.875rem;
  font-weight: 600;
}

.btn-save:hover { background: #2b6cb0; }
</style>
