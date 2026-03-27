# Frontend Documentation

## Overview

The frontend is a **Vue 3** single-page application built with **Vite**, using **Pinia** for state management, **Vue Router** for navigation, and **Bootstrap 5** for all UI components and styling.

Bootstrap 5 is imported globally in `src/main.js` alongside `bootstrap-icons`. The dark color scheme is applied globally via `data-bs-theme="dark"` set in `App.vue`.

---

## Dependencies

| Package           | Version | Purpose                                |
| ----------------- | ------- | -------------------------------------- |
| `bootstrap`       | ^5.3.3  | UI components, layout, utility classes |
| `bootstrap-icons` | ^1.11.3 | Icon font used throughout the UI       |
| `vue`             | ^3.5.13 | Frontend framework                     |
| `vue-router`      | ^4.4.5  | Client-side routing                    |
| `pinia`           | ^2.2.6  | State management                       |
| `axios`           | ^1.7.9  | HTTP client                            |

---

## Styling Conventions

- **Always use Bootstrap utility classes** — avoid custom CSS unless strictly necessary.
- **Dark theme**: Bootstrap's `data-bs-theme="dark"` is set on `<html>` in `App.vue`.
- **Role badges**: Use Bootstrap `badge` classes. A `roleBadgeMap` object maps role strings to the appropriate Bootstrap badge class string. This pattern is used in both `NavBar.vue` and `AdminView.vue`.
- **Responsive layout**: Use Bootstrap grid (`row`/`col-*`) and `container-xl` for content areas.

---

## Components

### `NavBar.vue`

**Location:** `src/components/NavBar.vue`

**Purpose:** Top navigation bar shown on all authenticated pages inside `DashboardView`.

**Props:** None (reads from `useAuthStore()`).

**Behavior:**

- Renders a Bootstrap `navbar navbar-dark bg-dark` that is `sticky-top`.
- Collapses to a hamburger menu on small screens (`navbar-expand-md`).
- Displays links to `/studies` and `/admin` (admin-only, controlled via `auth.isAdmin`).
- Shows a role badge (colored via `roleBadgeMap`), the current username, and a logout button.
- Uses `auth.isAdmin` from the auth store for role-based rendering — never checks `auth.role` directly.

---

### `StudyTable.vue`

**Location:** `src/components/StudyTable.vue`

**Purpose:** Displays a paginated list of DICOM studies in a responsive Bootstrap table.

**Props:**
| Prop | Type | Default | Description |
|---|---|---|---|
| `studies` | `Array` | `[]` | Array of study objects to display |

**Emits:**
| Event | Payload | Description |
|---|---|---|
| `select` | `study` | Emitted when a row is clicked |
| `delete` | `study` | Emitted when the delete button is clicked |

**Behavior:**

- Uses `table table-hover table-sm` Bootstrap classes with a `table-dark` header.
- Patient column displays patient name (or patient ID) with a clickable link to the patient detail page.
- Shows a warning icon with tooltip when a study has no associated patient or patient data is unavailable.
- Tooltips are initialized using Bootstrap's tooltip component on mount.
- The delete button (`btn btn-outline-danger btn-sm`) is only shown when `auth.canDelete` is `true`.

---

### `UserForm.vue`

**Location:** `src/components/UserForm.vue`

**Purpose:** Modal form for creating or editing a user. Used exclusively in `AdminView`.

**Props:**
| Prop | Type | Default | Description |
|---|---|---|---|
| `user` | `Object\|null` | `null` | The user to edit. If `null`, renders in create mode. |

**Emits:**
| Event | Payload | Description |
|---|---|---|
| `save` | `payload` | Emitted with the form data on submit |
| `cancel` | — | Emitted when the modal is dismissed |

**Behavior:**

- Rendered as a Bootstrap `modal d-block` overlay with a semi-transparent backdrop.
- Uses `form-control`, `form-select`, `form-check` for inputs.
- In edit mode, the password field is optional (blank = keep existing).
- Clicking outside the modal (`.self`) emits `cancel`.

---

### `DicomThumbnail.vue`

**Location:** `src/components/DicomThumbnail.vue`

**Purpose:** Displays a single DICOM instance as a clickable thumbnail card. Clicking downloads the `.dcm` file.

**Props:**
| Prop | Type | Required | Description |
|---|---|---|---|
| `instance` | `Object` | Yes | DICOM instance object (must include `id`, `instance_number`, `thumbnail_path`) |

**Behavior:**

- Renders a Bootstrap `card` with a `ratio ratio-1x1` image area.
- Falls back to a `bi-file-earmark-medical` icon placeholder if no thumbnail is available or the image fails to load (`imgError` ref).
- On click, triggers an authenticated download of the raw `.dcm` file via the API.

---

## Stores

### `stores/patients.js` — `usePatientsStore`

**Purpose:** Pinia store for patient data fetching. Exposes `loading` and `error` reactive refs, and two async actions.

**Actions:**
| Action | Signature | Description |
|---|---|---|
| `fetchPatient` | `fetchPatient(id)` | `GET /patients/{id}` — returns the patient object or `null` on error. Sets `loading` and `error`. |
| `fetchPatientStudies` | `fetchPatientStudies(id)` | `GET /patients/{id}/studies?limit=500` — returns an array of study objects (empty array on error). |

**Usage:** Import with `import { usePatientsStore } from '@/stores/patients.js'` and call the async actions inside `onMounted`.

---

## Views

### `LoginView.vue`

**Location:** `src/views/LoginView.vue`

**Purpose:** Full-page login form.

**Layout:** `min-vh-100` centered container with a `card shadow-lg`.

**Behavior:**

- Submits `username` and `password` to `auth.login()`.
- Displays a Bootstrap `alert alert-danger` on error.
- Shows a Bootstrap `spinner-border` during the loading state.
- Redirects to `?redirect` query param or `/studies` on success.

---

### `DashboardView.vue`

**Location:** `src/views/DashboardView.vue`

**Purpose:** Layout shell for all authenticated routes.

**Layout:** `d-flex flex-column min-vh-100` with `NavBar` at the top and a `container-xl` main content area.

---

### `StudyListView.vue`

**Location:** `src/views/StudyListView.vue`

**Purpose:** Main worklist — lists DICOM studies with filtering and pagination.

**Behavior:**

- Filter row uses Bootstrap `row g-2` grid with `form-control form-control-sm` inputs.
- Loading state shows a `spinner-border`; errors show `alert alert-danger`.
- Pagination uses Bootstrap `pagination pagination-sm` with `page-item`/`page-link`.
- Delegates table rendering to `StudyTable.vue`.

---

### `StudyDetailView.vue`

**Location:** `src/views/StudyDetailView.vue`

**Purpose:** Detailed view of a single study including all series and instance thumbnails.

**Behavior:**

- Study metadata shown in a Bootstrap `card`.
- Each series is rendered as its own `card` with a `card-header` (modality badge + series info).
- Instances rendered in a Bootstrap responsive grid (`row row-cols-2 row-cols-sm-3 ... g-2`) using `DicomThumbnail`.
- Download button uses `btn btn-primary`.

---

### `AdminView.vue`

**Location:** `src/views/AdminView.vue`

**Purpose:** User management panel (admin-only).

**Behavior:**

- Users listed in a `table table-hover table-sm` with a `table-dark` header.
- Role badges use `roleBadgeMap` for consistent Bootstrap badge color classes.
- Active/inactive status uses `badge bg-success` / `badge bg-danger`.
- Edit/delete action buttons are `btn-outline-secondary` / `btn-outline-danger`.
- The currently logged-in user's delete button is disabled.
- Opens `UserForm.vue` modal for create/edit operations.

---

### `PatientView.vue`

**Location:** `src/views/PatientView.vue`

**Purpose:** Displays a patient's demographic information and lists all DICOM studies belonging to them.

**Route:** `/patients/:id` (child of `/`, requires authentication)

**Props:**
| Prop | Type | Required | Description |
|---|---|---|---|
| `id` | `String` | Yes | The patient's DB integer ID (from the URL parameter) |

**Behavior:**

- Uses `usePatientsStore()` to fetch patient demographics and their studies in parallel via `Promise.all`.
- Loading state shows a `spinner-border`; errors show `alert alert-danger`.
- Patient info card shows name, DICOM Patient ID, date of birth, and sex.
- Patient notes card displays custom notes with an edit button (shown when `auth.canEdit` is `true`).
- Clicking the edit button opens a Bootstrap modal (`modal d-block`) with a textarea for editing notes (max 2000 characters).
- Notes are saved via `PATCH /patients/{id}` and immediately reflected in the UI upon successful save.
- Each study is rendered as a clickable `card` that navigates to `/studies/:id`.
- Displays study description, date, and referring physician for each study.
- A "Back to Worklist" link returns the user to `/studies`.
