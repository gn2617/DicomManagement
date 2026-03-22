import { createRouter, createWebHistory } from "vue-router";
import { useAuthStore } from "@/stores/auth.js";

const routes = [
  {
    path: "/login",
    name: "Login",
    component: () => import("@/views/LoginView.vue"),
    meta: { public: true },
  },
  {
    path: "/",
    component: () => import("@/views/DashboardView.vue"),
    meta: { requiresAuth: true },
    children: [
      {
        path: "",
        redirect: "/studies",
      },
      {
        path: "/studies",
        name: "Studies",
        component: () => import("@/views/StudyListView.vue"),
      },
      {
        path: "/studies/:id",
        name: "StudyDetail",
        component: () => import("@/views/StudyDetailView.vue"),
        props: true,
      },
      {
        path: "/patients",
        name: "Patients",
        component: () => import("@/views/PatientsListView.vue"),
      },
      {
        path: "/patients/:id",
        name: "PatientDetail",
        component: () => import("@/views/PatientView.vue"),
        props: true,
      },
      {
        path: "/admin",
        name: "Admin",
        component: () => import("@/views/AdminView.vue"),
        meta: { requiresAdmin: true },
      },
    ],
  },
  {
    path: "/:pathMatch(.*)*",
    redirect: "/studies",
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

// Navigation guard
router.beforeEach((to) => {
  const auth = useAuthStore();

  if (!to.meta.public && !auth.isLoggedIn) {
    return { name: "Login", query: { redirect: to.fullPath } };
  }

  if (to.meta.requiresAdmin && !auth.isAdmin) {
    return { name: "Studies" };
  }
});

export default router;
