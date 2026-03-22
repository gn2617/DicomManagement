<template>
  <div
    class="min-vh-100 d-flex align-items-center justify-content-center"
    style="background: linear-gradient(135deg, #1a1d29 0%, #2d3748 100%)"
  >
    <div
      class="card shadow-lg"
      style="
        width: 100%;
        max-width: 440px;
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.1);
      "
    >
      <div class="card-body p-4 p-md-5">
        <!-- Header -->
        <div class="text-center mb-4">
          <div class="mb-3">
            <i
              class="bi bi-hospital"
              style="font-size: 3.5rem; color: #60a5fa"
            ></i>
          </div>
          <h1 class="h3 fw-bold mb-2" style="letter-spacing: -0.5px">
            DICOM Management
          </h1>
          <p class="text-secondary small mb-0">
            Sign in to access your studies
          </p>
        </div>

        <form @submit.prevent="handleLogin">
          <div class="mb-3">
            <label for="username" class="form-label fw-semibold small"
              >Username</label
            >
            <input
              id="username"
              v-model="form.username"
              type="text"
              class="form-control form-control-lg"
              placeholder="Enter username"
              autocomplete="username"
              required
            />
          </div>

          <div class="mb-4">
            <label for="password" class="form-label fw-semibold small"
              >Password</label
            >
            <input
              id="password"
              v-model="form.password"
              type="password"
              class="form-control form-control-lg"
              placeholder="Enter password"
              autocomplete="current-password"
              required
            />
          </div>

          <div
            v-if="errorMsg"
            class="alert alert-danger py-2 small mb-3"
            role="alert"
          >
            <i class="bi bi-exclamation-triangle-fill me-2"></i>{{ errorMsg }}
          </div>

          <button
            type="submit"
            class="btn btn-primary btn-lg w-100 fw-semibold"
            :disabled="loading"
            style="border-radius: 10px; padding: 0.75rem"
          >
            <span
              v-if="loading"
              class="spinner-border spinner-border-sm me-2"
              role="status"
            ></span>
            {{ loading ? "Signing in..." : "Sign In" }}
          </button>
        </form>

        <div class="text-center mt-4">
          <p class="text-secondary small mb-0">
            <i class="bi bi-shield-check me-1"></i>Secure authentication
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from "vue";
import { useRouter, useRoute } from "vue-router";
import { useAuthStore } from "@/stores/auth.js";

const auth = useAuthStore();
const router = useRouter();
const route = useRoute();

const form = ref({ username: "", password: "" });
const loading = ref(false);
const errorMsg = ref("");

async function handleLogin() {
  loading.value = true;
  errorMsg.value = "";
  try {
    await auth.login(form.value.username, form.value.password);
    const redirect = route.query.redirect || "/studies";
    router.push(redirect);
  } catch (err) {
    errorMsg.value =
      err.response?.data?.detail || "Login failed. Check your credentials.";
  } finally {
    loading.value = false;
  }
}
</script>
