<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from "vue";
import { Button, Input, Label, Badge, Empty } from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";
import { getSessionToken, clearSessionToken } from "@/lib/api";

const {
  IconPlus,
  IconChevronRight,
  IconClock,
  IconTrash,
  IconEdit,
  IconAlertCircle,
  IconCheckCircle,
} = Icons;
const navigate = useNavigate();

const USER_EMAIL = "susan.raya@quorq.ai";
const MAX_BOOKS_PER_SHELF = 50;

const line = "rgba(23,23,23,0.12)";
const lineStrong = "rgba(23,23,23,0.24)";
const tint = "rgba(23,23,23,0.045)";
const ring = { "--tw-ring-color": "#171717", "--tw-ring-offset-color": "#ffffff" };

const shelves = ref([]);
const loadError = ref("");

const loading = ref(true);
const syncedAt = ref("");
const query = ref("");
const newName = ref("");
const formError = ref("");
const saving = ref(false);
const toast = ref("");
const notFound = ref(null);
const confirmId = ref(null);
const deletingId = ref(null);
const deleteError = ref("");
const renamingId = ref(null);
const renameValue = ref("");
const renameError = ref("");
const renaming = ref(false);
const nameInput = ref(null);
const signingOut = ref(false);

const timers = [];
function later(fn, ms) {
  timers.push(setTimeout(fn, ms));
}
onUnmounted(() => timers.forEach(clearTimeout));

// AC-013/AC-014: the shelves view's own data, read straight from the server so a new
// account with no shelves yet sees the empty state and an account with shelves sees them.
async function loadShelves() {
  loading.value = true;
  loadError.value = "";
  try {
    const { data, error } = await api.GET("/api/shelves");
    if (error) {
      loadError.value = "Something went wrong loading your shelves. Please try again.";
      return;
    }
    shelves.value = (data ?? []).map((shelf) => ({
      id: shelf.id,
      name: shelf.name,
      books: shelf.book_count,
      added: null,
      fresh: false,
    }));
    syncedAt.value = "just now";
  } catch {
    loadError.value = "Something went wrong loading your shelves. Please try again.";
  } finally {
    loading.value = false;
  }
}

onMounted(loadShelves);

const visible = computed(() => {
  const q = query.value.trim().toLowerCase();
  return q ? shelves.value.filter((s) => s.name.toLowerCase().includes(q)) : shelves.value;
});
const totalBooks = computed(() => shelves.value.reduce((n, s) => n + s.books, 0));

function say(msg) {
  toast.value = msg;
  later(() => {
    if (toast.value === msg) toast.value = "";
  }, 4000);
}

function refresh() {
  loadShelves();
}

// AC-010/AC-011/AC-012: create the shelf through the real API. The server is the single
// source of truth for the 1-100 character rule and for per-user name uniqueness, so the
// screen shows whatever message it returns rather than re-guessing the rule locally.
async function createShelf() {
  const name = newName.value.trim();
  formError.value = "";
  saving.value = true;
  try {
    const { data, error } = await api.POST("/api/shelves", { body: { name } });
    if (error) {
      formError.value = error.message;
      return;
    }
    shelves.value.unshift({
      id: data.id,
      name: data.name,
      books: data.book_count,
      added: null,
      fresh: true,
    });
    newName.value = "";
    say('Shelf "' + data.name + '" created.');
    nextTick(() => {
      const row = shelves.value.find((s) => s.id === data.id);
      later(() => {
        if (row) row.fresh = false;
      }, 30);
    });
  } catch {
    formError.value = "Something went wrong creating the shelf. Please try again.";
  } finally {
    saving.value = false;
  }
}

function startRename(shelf) {
  confirmId.value = null;
  renamingId.value = shelf.id;
  renameValue.value = shelf.name;
  renameError.value = "";
}

// AC-015/AC-016/AC-017: rename through the real API. The server re-checks the 1-100
// character rule and per-user name uniqueness, so the screen shows whatever message it
// returns rather than re-guessing the rule locally.
async function saveRename(shelf) {
  const name = renameValue.value.trim();
  renameError.value = "";
  renaming.value = true;
  try {
    const { data, error } = await api.PATCH("/api/shelves/{id}", {
      params: { path: { id: String(shelf.id) } },
      body: { name },
    });
    if (error) {
      renameError.value = error.message;
      return;
    }
    const was = shelf.name;
    shelf.name = data.name;
    renamingId.value = null;
    renameError.value = "";
    say('Renamed "' + was + '" to "' + data.name + '".');
  } catch {
    renameError.value = "Something went wrong renaming the shelf. Please try again.";
  } finally {
    renaming.value = false;
  }
}

// AC-018/AC-019/AC-020: the confirmation prompt (role="alertdialog" above) is shown before
// anything is removed; only confirming here calls the delete endpoint, and canceling just
// closes the prompt (confirmId = null) leaving the shelf and its books untouched.
async function removeShelf(shelf) {
  if (shelf.missing) {
    shelves.value = shelves.value.filter((s) => s.id !== shelf.id);
    confirmId.value = null;
    if (notFound.value && notFound.value.id === shelf.id) notFound.value = null;
    say('Shelf "' + shelf.name + '" and its ' + shelf.books + " books were deleted.");
    return;
  }
  deleteError.value = "";
  deletingId.value = shelf.id;
  try {
    const { error } = await api.DELETE("/api/shelves/{id}", {
      params: { path: { id: String(shelf.id) } },
    });
    if (error) {
      deleteError.value = "Something went wrong deleting the shelf. Please try again.";
      return;
    }
    shelves.value = shelves.value.filter((s) => s.id !== shelf.id);
    confirmId.value = null;
    if (notFound.value && notFound.value.id === shelf.id) notFound.value = null;
    say('Shelf "' + shelf.name + '" and its ' + shelf.books + " books were deleted.");
  } catch {
    deleteError.value = "Something went wrong deleting the shelf. Please try again.";
  } finally {
    deletingId.value = null;
  }
}

function openShelf(shelf) {
  if (shelf.missing) {
    notFound.value = shelf;
    return;
  }
  navigate("shelf-detail");
}

function focusNew() {
  if (nameInput.value && nameInput.value.focus) nameInput.value.focus();
}

function fillFor(shelf) {
  return Math.max(3, Math.round((shelf.books / MAX_BOOKS_PER_SHELF) * 100));
}

// AC-007: ending the session, on the server first so the token is revoked, then always
// locally and back to sign-in, even if the server call fails (the token still has to stop
// working locally rather than leave the screen signed in with a dead session).
async function signOut() {
  if (signingOut.value) return;
  signingOut.value = true;
  try {
    const token = getSessionToken();
    if (token) {
      await api.POST("/api/auth/signout", { body: { token } });
    }
  } catch {
    // Best-effort: the session still ends locally below.
  } finally {
    clearSessionToken();
    signingOut.value = false;
    navigate("sign-in");
  }
}
</script>

<template>
  <div
    class="min-h-full"
    :style="{
      backgroundColor: brand.backgroundColor,
      color: brand.primaryColor,
      fontFamily: brand.fontBody,
    }"
  >
    <div
      class="mx-auto w-full max-w-[640px] px-5 pb-5 pt-5"
      style="font-variant-numeric: tabular-nums"
    >
      <header class="flex flex-wrap items-start justify-between gap-2.5">
        <div>
          <h1
            class="text-[20px] font-semibold leading-[1.4]"
            :style="{ fontFamily: brand.fontHeading }"
          >
            My shelves
          </h1>
          <p class="mt-1 text-[14px] leading-[1.5]" :style="{ color: brand.neutralColor }">
            {{ shelves.length }} shelves, {{ totalBooks }} books. Signed in as {{ USER_EMAIL }}.
          </p>
        </div>
        <button
          type="button"
          class="h-11 rounded-full border px-5 text-[14px] font-medium transition-colors duration-150 ease-[cubic-bezier(0.4,0,0.2,1)] hover:bg-[rgba(23,23,23,0.045)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none disabled:opacity-60"
          :style="{ borderColor: lineStrong, ...ring }"
          :disabled="signingOut"
          @click="signOut"
        >
          Sign out
        </button>
      </header>

      <div
        class="mt-2.5 flex items-center gap-2 text-[12px]"
        :style="{ color: brand.neutralColor }"
      >
        <span v-if="loading" class="inline-flex items-center gap-1.5">
          <IconClock class="h-3.5 w-3.5" aria-hidden="true" /> Reading your shelves from the
          database
        </span>
        <span v-else class="inline-flex items-center gap-1.5">
          <IconCheckCircle class="h-3.5 w-3.5" aria-hidden="true" /> Saved. Synced {{ syncedAt }}.
        </span>
        <button
          type="button"
          class="rounded-full px-2 py-1 underline underline-offset-2 transition-colors duration-100 hover:text-black focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
          :style="ring"
          @click="refresh"
        >
          Refresh
        </button>
      </div>

      <p
        v-if="toast"
        role="status"
        aria-live="polite"
        class="mt-2.5 rounded-[12px] border px-2.5 py-2 text-[14px]"
        :style="{ borderColor: line, backgroundColor: tint }"
      >
        {{ toast }}
      </p>

      <div
        v-if="notFound"
        role="alert"
        class="mt-2.5 rounded-[12px] border p-5"
        :style="{ borderColor: lineStrong }"
      >
        <h2 class="flex items-center gap-2 text-[16px] font-semibold">
          <IconAlertCircle class="h-4 w-4" aria-hidden="true" /> Shelf not found
        </h2>
        <p class="mt-1.5 text-[14px] leading-[1.5]" :style="{ color: brand.neutralColor }">
          "{{ notFound.name }}" is no longer on your account. It was probably deleted on another
          device. Your other shelves are untouched.
        </p>
        <div class="mt-2.5 flex flex-wrap gap-2">
          <Button
            class="h-11 rounded-full px-5 text-[14px]"
            :style="{ backgroundColor: brand.primaryColor, color: brand.backgroundColor, ...ring }"
            @click="removeShelf(notFound)"
            >Remove it from my list</Button
          >
          <button
            type="button"
            class="h-11 rounded-full border px-5 text-[14px] transition-colors duration-150 hover:bg-[rgba(23,23,23,0.045)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
            :style="{ borderColor: lineStrong, ...ring }"
            @click="notFound = null"
          >
            Keep it for now
          </button>
        </div>
      </div>

      <!-- Create a shelf: the primary job of this screen -->
      <section
        class="mt-5 rounded-[12px] border p-5"
        :style="{ borderColor: lineStrong }"
        aria-labelledby="new-shelf-h"
      >
        <h2
          id="new-shelf-h"
          class="text-[18px] font-semibold"
          :style="{ fontFamily: brand.fontHeading }"
        >
          Start a new shelf
        </h2>
        <p class="mt-1 text-[14px] leading-[1.5]" :style="{ color: brand.neutralColor }">
          Name it the way you think about it: "Reading now", "Danish crime". Each shelf holds up to
          {{ MAX_BOOKS_PER_SHELF }} books.
        </p>
        <form class="mt-2.5" novalidate @submit.prevent="createShelf">
          <Label for="shelf-name" class="block text-[12px] font-medium">Shelf name</Label>
          <div class="mt-1.5 flex flex-col gap-2 sm:flex-row">
            <Input
              id="shelf-name"
              ref="nameInput"
              v-model="newName"
              maxlength="140"
              :aria-invalid="formError ? 'true' : 'false'"
              aria-describedby="shelf-name-help"
              class="h-11 flex-1 rounded-[12px] border px-2.5 text-[16px]"
              :style="{ borderColor: formError ? brand.primaryColor : lineStrong, ...ring }"
              placeholder="Winter reading"
            />
            <Button
              type="submit"
              :disabled="saving"
              class="h-11 rounded-full px-5 text-[14px] font-medium transition-opacity duration-150 disabled:opacity-60 motion-reduce:transition-none"
              :style="{
                backgroundColor: brand.primaryColor,
                color: brand.backgroundColor,
                ...ring,
              }"
            >
              <span v-if="saving">Creating...</span>
              <span v-else class="inline-flex items-center gap-1.5"
                ><IconPlus class="h-4 w-4" aria-hidden="true" /> Create shelf</span
              >
            </Button>
          </div>
          <p
            v-if="formError"
            id="shelf-name-help"
            class="mt-1.5 flex items-start gap-1.5 text-[14px] font-medium"
          >
            <IconAlertCircle class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />{{ formError }}
          </p>
          <p
            v-else
            id="shelf-name-help"
            class="mt-1.5 text-[12px]"
            :style="{ color: brand.neutralColor }"
          >
            {{ newName.trim().length }} of 100 characters used. Names must be different from your
            other shelves.
          </p>
        </form>
      </section>

      <section class="mt-5" aria-labelledby="list-h">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <h2
            id="list-h"
            class="text-[18px] font-semibold"
            :style="{ fontFamily: brand.fontHeading }"
          >
            All shelves
          </h2>
          <div class="flex items-center gap-2">
            <Label for="shelf-filter" class="text-[12px]" :style="{ color: brand.neutralColor }"
              >Find</Label
            >
            <Input
              id="shelf-filter"
              v-model="query"
              type="search"
              placeholder="Shelf name"
              class="h-11 w-44 rounded-[12px] border px-2.5 text-[14px]"
              :style="{ borderColor: lineStrong, ...ring }"
            />
          </div>
        </div>

        <!-- Loading: the list's own shape, not a spinner -->
        <ul v-if="loading" class="mt-2.5 space-y-2" aria-hidden="true">
          <li
            v-for="n in 4"
            :key="n"
            class="flex items-center gap-2.5 rounded-[12px] border p-2.5"
            :style="{ borderColor: line }"
          >
            <span class="h-10 w-1 rounded-full" :style="{ backgroundColor: tint }"></span>
            <span class="flex-1 space-y-1.5">
              <span
                class="block h-4 w-40 rounded-full animate-pulse motion-reduce:animate-none"
                :style="{ backgroundColor: tint }"
              ></span>
              <span
                class="block h-3 w-28 rounded-full animate-pulse motion-reduce:animate-none"
                :style="{ backgroundColor: tint }"
              ></span>
            </span>
          </li>
        </ul>

        <!-- Could not load the shelves -->
        <div
          v-else-if="loadError"
          role="alert"
          class="mt-2.5 rounded-[12px] border p-5"
          :style="{ borderColor: lineStrong }"
        >
          <h2 class="flex items-center gap-2 text-[16px] font-semibold">
            <IconAlertCircle class="h-4 w-4" aria-hidden="true" /> Couldn't load your shelves
          </h2>
          <p class="mt-1.5 text-[14px] leading-[1.5]" :style="{ color: brand.neutralColor }">
            {{ loadError }}
          </p>
          <Button
            class="mt-2.5 h-11 rounded-full px-5 text-[14px]"
            :style="{ backgroundColor: brand.primaryColor, color: brand.backgroundColor, ...ring }"
            @click="loadShelves"
            >Try again</Button
          >
        </div>

        <!-- First use -->
        <div
          v-else-if="shelves.length === 0"
          class="mt-2.5 rounded-[12px] border p-5"
          :style="{ borderColor: line }"
        >
          <Empty
            title="Nothing on the shelves yet"
            description="Your account has no shelves. Create one above and it will show up here, newest first, ready for its first book."
          >
            <template #action>
              <Button
                class="h-11 rounded-full px-5 text-[14px]"
                :style="{
                  backgroundColor: brand.primaryColor,
                  color: brand.backgroundColor,
                  ...ring,
                }"
                @click="focusNew"
                >Name your first shelf</Button
              >
            </template>
          </Empty>
        </div>

        <!-- No match -->
        <div
          v-else-if="visible.length === 0"
          class="mt-2.5 rounded-[12px] border p-5"
          :style="{ borderColor: line }"
        >
          <Empty
            title="No shelf matches that"
            :description="
              'None of your ' +
              shelves.length +
              ' shelves has “' +
              query.trim() +
              '” in its name. Try part of the name instead.'
            "
          >
            <template #action>
              <Button
                class="h-11 rounded-full border px-5 text-[14px]"
                :style="{
                  borderColor: lineStrong,
                  backgroundColor: brand.backgroundColor,
                  color: brand.primaryColor,
                  ...ring,
                }"
                @click="query = ''"
                >Clear the search</Button
              >
            </template>
          </Empty>
        </div>

        <ul v-else class="mt-2.5 space-y-2">
          <li
            v-for="shelf in visible"
            :key="shelf.id"
            class="rounded-[12px] border transition-all duration-200 ease-[cubic-bezier(0.4,0,0.2,1)] motion-reduce:transition-none"
            :class="shelf.fresh ? 'opacity-0 translate-y-1' : 'opacity-100 translate-y-0'"
            :style="{
              borderColor: confirmId === shelf.id || renamingId === shelf.id ? lineStrong : line,
            }"
          >
            <!-- Rename -->
            <form
              v-if="renamingId === shelf.id"
              class="p-2.5"
              novalidate
              @submit.prevent="saveRename(shelf)"
            >
              <Label :for="'rename-' + shelf.id" class="block text-[12px] font-medium"
                >New name for "{{ shelf.name }}"</Label
              >
              <div class="mt-1.5 flex flex-col gap-2 sm:flex-row">
                <Input
                  :id="'rename-' + shelf.id"
                  v-model="renameValue"
                  maxlength="140"
                  :aria-invalid="renameError ? 'true' : 'false'"
                  class="h-11 flex-1 rounded-[12px] border px-2.5 text-[16px]"
                  :style="{ borderColor: renameError ? brand.primaryColor : lineStrong, ...ring }"
                />
                <div class="flex gap-2">
                  <Button
                    type="submit"
                    :disabled="renaming"
                    class="h-11 rounded-full px-5 text-[14px] disabled:opacity-60"
                    :style="{
                      backgroundColor: brand.primaryColor,
                      color: brand.backgroundColor,
                      ...ring,
                    }"
                    ><span v-if="renaming">Saving...</span><span v-else>Save name</span></Button
                  >
                  <button
                    type="button"
                    :disabled="renaming"
                    class="h-11 rounded-full border px-5 text-[14px] transition-colors duration-150 hover:bg-[rgba(23,23,23,0.045)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none disabled:opacity-60"
                    :style="{ borderColor: lineStrong, ...ring }"
                    @click="renamingId = null"
                  >
                    Cancel
                  </button>
                </div>
              </div>
              <p v-if="renameError" class="mt-1.5 flex items-start gap-1.5 text-[14px] font-medium">
                <IconAlertCircle class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />{{
                  renameError
                }}
              </p>
            </form>

            <div v-else class="flex items-stretch gap-2.5 p-2.5">
              <!-- spine: how full the shelf is, out of 50 -->
              <span
                class="flex w-1 shrink-0 items-end overflow-hidden rounded-full"
                :style="{ backgroundColor: tint }"
                aria-hidden="true"
              >
                <span
                  class="block w-full rounded-full transition-all duration-200 motion-reduce:transition-none"
                  :style="{ height: fillFor(shelf) + '%', backgroundColor: brand.primaryColor }"
                ></span>
              </span>
              <button
                type="button"
                class="flex min-h-[44px] flex-1 items-center gap-2 rounded-[12px] px-1 text-left transition-colors duration-100 hover:bg-[rgba(23,23,23,0.045)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
                :style="ring"
                @click="openShelf(shelf)"
              >
                <span class="min-w-0 flex-1">
                  <span class="flex flex-wrap items-center gap-2">
                    <span class="truncate text-[16px] font-medium">{{ shelf.name }}</span>
                    <Badge
                      v-if="shelf.books >= MAX_BOOKS_PER_SHELF"
                      class="rounded-full border px-2 py-0.5 text-[12px] font-medium"
                      :style="{
                        borderColor: lineStrong,
                        backgroundColor: brand.backgroundColor,
                        color: brand.primaryColor,
                      }"
                      >Full</Badge
                    >
                    <Badge
                      v-else-if="shelf.books === 0"
                      class="rounded-full border px-2 py-0.5 text-[12px]"
                      :style="{
                        borderColor: line,
                        backgroundColor: brand.backgroundColor,
                        color: brand.neutralColor,
                      }"
                      >Empty</Badge
                    >
                  </span>
                  <span class="mt-0.5 block text-[12px]" :style="{ color: brand.neutralColor }">
                    <template v-if="shelf.books === 0"
                      >No books yet. Open it to add the first.</template
                    >
                    <template v-else
                      >{{ shelf.books }} of {{ MAX_BOOKS_PER_SHELF }} books. Last added
                      {{ shelf.added }}.</template
                    >
                  </span>
                </span>
                <IconChevronRight class="h-4 w-4 shrink-0" aria-hidden="true" />
              </button>
              <div class="flex shrink-0 items-center gap-1">
                <button
                  type="button"
                  :aria-label="'Rename ' + shelf.name"
                  class="flex h-11 w-11 items-center justify-center rounded-full transition-colors duration-100 hover:bg-[rgba(23,23,23,0.045)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
                  :style="ring"
                  @click="startRename(shelf)"
                >
                  <IconEdit class="h-4 w-4" aria-hidden="true" />
                </button>
                <button
                  type="button"
                  :aria-label="'Delete ' + shelf.name"
                  class="flex h-11 w-11 items-center justify-center rounded-full transition-colors duration-100 hover:bg-[rgba(23,23,23,0.045)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none"
                  :style="ring"
                  @click="
                    confirmId = confirmId === shelf.id ? null : shelf.id;
                    deleteError = '';
                  "
                >
                  <IconTrash class="h-4 w-4" aria-hidden="true" />
                </button>
              </div>
            </div>

            <div
              v-if="confirmId === shelf.id"
              role="alertdialog"
              :aria-label="'Confirm deleting ' + shelf.name"
              class="border-t px-2.5 py-2.5"
              :style="{ borderColor: line, backgroundColor: tint }"
            >
              <p class="text-[14px] leading-[1.5]">
                Delete "{{ shelf.name }}" and its {{ shelf.books }} books? This is permanent. There
                is no trash and no undo.
              </p>
              <p v-if="deleteError" class="mt-1.5 flex items-start gap-1.5 text-[14px] font-medium">
                <IconAlertCircle class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />{{
                  deleteError
                }}
              </p>
              <div class="mt-2 flex flex-wrap gap-2">
                <Button
                  :disabled="deletingId === shelf.id"
                  class="h-11 rounded-full px-5 text-[14px] disabled:opacity-60"
                  :style="{
                    backgroundColor: brand.primaryColor,
                    color: brand.backgroundColor,
                    ...ring,
                  }"
                  @click="removeShelf(shelf)"
                  ><span v-if="deletingId === shelf.id">Deleting...</span
                  ><span v-else>Delete shelf</span></Button
                >
                <button
                  type="button"
                  :disabled="deletingId === shelf.id"
                  class="h-11 rounded-full border px-5 text-[14px] transition-colors duration-150 hover:bg-[rgba(255,255,255,0.8)] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 motion-reduce:transition-none disabled:opacity-60"
                  :style="{ borderColor: lineStrong, ...ring }"
                  @click="confirmId = null"
                >
                  Keep it
                </button>
              </div>
            </div>
          </li>
        </ul>
      </section>

      <footer
        class="mt-5 border-t pt-5 text-[12px] leading-[1.5]"
        :style="{ borderColor: line, color: brand.neutralColor }"
      >
        <p>book2 vue django. Only your own shelves and books are ever shown here.</p>
        <p class="mt-1">
          Every shelf holds up to {{ MAX_BOOKS_PER_SHELF }} books. Shelves and books live in
          PostgreSQL and survive a restart.
        </p>
      </footer>
    </div>
  </div>
</template>
