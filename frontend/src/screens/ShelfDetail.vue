<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, nextTick } from "vue";
import { Button, Input, Label, Badge, Tabs, Empty } from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";

const { IconPlus, IconCheck, IconClock, IconTrash, IconEdit, IconArrowLeft, IconAlertCircle } =
  Icons;
const navigate = useNavigate();

const MAX_BOOKS_PER_SHELF = 50;

const line = brand.neutralColor + "33";
const lineStrong = brand.neutralColor + "66";
const muted = brand.neutralColor;
const faint = brand.neutralColor + "22";

const shelf = { id: 4, user_id: 11, name: "Winter reading", created_at: "2026-11-02T18:20:00" };

// AC-024: the shelf's books, newest-added first. The server is the one place that order
// is decided (GET returns them newest-first already), so the list is shown in the order
// the response arrives in, never re-sorted here.
const books = ref([]);

const phase = ref("loading");
const syncState = ref("fresh");
const lastSynced = ref("");
let toastTimer = null;

async function loadBooks() {
  try {
    const { data, error } = await api.GET("/api/shelves/{id}/books", {
      params: { path: { id: String(shelf.id) } },
    });
    if (error) {
      syncState.value = "offline";
      return;
    }
    books.value = (data ?? []).map((b) => ({
      id: b.id,
      title: b.title,
      author: b.author,
      is_read: b.is_read,
    }));
    syncState.value = "fresh";
    const d = new Date();
    lastSynced.value =
      String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
  } catch {
    syncState.value = "offline";
  } finally {
    phase.value = "ready";
  }
}

onMounted(() => {
  loadBooks();
});
onUnmounted(() => {
  clearTimeout(toastTimer);
});

function refresh() {
  if (syncState.value === "syncing") return;
  syncState.value = "syncing";
  loadBooks();
}

const toast = ref("");
function say(msg) {
  toast.value = msg;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {
    toast.value = "";
  }, 2600);
}

const readCount = computed(() => books.value.filter((b) => b.is_read).length);
const unreadCount = computed(() => books.value.length - readCount.value);
const isFull = computed(() => books.value.length >= MAX_BOOKS_PER_SHELF);
const freeSlots = computed(() => MAX_BOOKS_PER_SHELF - books.value.length);

const slots = computed(() => {
  const ordered = [...books.value].slice().reverse();
  const out = [];
  for (let i = 0; i < MAX_BOOKS_PER_SHELF; i++) {
    const b = ordered[i];
    out.push({ i, state: b ? (b.is_read ? "read" : "unread") : "free" });
  }
  return out;
});
function slotStyle(s) {
  if (s.state === "read") return { height: "20px", backgroundColor: brand.primaryColor };
  if (s.state === "unread") return { height: "12px", backgroundColor: lineStrong };
  return { height: "6px", backgroundColor: faint };
}

const tab = ref("all");
const tabs = computed(() => [
  { key: "all", label: "All " + books.value.length },
  { key: "unread", label: "Not read " + unreadCount.value },
  { key: "read", label: "Read " + readCount.value },
]);
const visible = computed(() => {
  if (tab.value === "read") return books.value.filter((b) => b.is_read);
  if (tab.value === "unread") return books.value.filter((b) => !b.is_read);
  return books.value;
});

const form = reactive({ title: "", author: "" });
const formError = reactive({ title: "", author: "", shelf: "" });
const titleEl = ref(null);
const enteringId = ref(null);
const adding = ref(false);

function focusTitle() {
  if (titleEl.value && titleEl.value.focus) titleEl.value.focus();
}

// AC-021/AC-022/AC-023: title and author are checked locally first so a missing field
// never reaches the server; whether the shelf is already at MAX_BOOKS_PER_SHELF is decided
// by the server, the one place that count is authoritative, so its message is shown as is.
async function addBook() {
  formError.title = form.title.trim() ? "" : "Give the book a title.";
  formError.author = form.author.trim() ? "" : "Name the author.";
  formError.shelf = "";
  if (formError.title || formError.author) return;
  if (adding.value) return;
  adding.value = true;
  try {
    const { data, error } = await api.POST("/api/shelves/{id}/books", {
      params: { path: { id: String(shelf.id) } },
      body: { title: form.title.trim(), author: form.author.trim() },
    });
    if (error) {
      formError.shelf = error.message || "Something went wrong adding the book. Please try again.";
      return;
    }
    const book = {
      id: data.id,
      title: data.title,
      author: data.author,
      is_read: data.is_read,
    };
    books.value.unshift(book);
    enteringId.value = book.id;
    form.title = "";
    form.author = "";
    if (tab.value === "read") tab.value = "all";
    say("Added " + book.title + " to " + shelf.name);
    nextTick(() =>
      requestAnimationFrame(() => {
        enteringId.value = null;
      }),
    );
  } catch {
    formError.shelf = "Something went wrong adding the book. Please try again.";
  } finally {
    adding.value = false;
  }
}

const togglingId = ref(null);

// AC-026/AC-027: the toggle is sent to the server and the status shown is the one the
// server confirms back, not an assumption; a failed request leaves the book as it was.
async function toggleRead(b) {
  if (togglingId.value === b.id) return;
  const next = !b.is_read;
  togglingId.value = b.id;
  try {
    const { data, error } = await api.PATCH("/api/books/{id}", {
      params: { path: { id: String(b.id) } },
      body: { is_read: next },
    });
    if (error) {
      say(error.message || "Something went wrong updating the book. Please try again.");
      return;
    }
    b.is_read = data.is_read;
    say(b.title + (b.is_read ? " is marked read" : " is back on the to-read list"));
  } catch {
    say("Something went wrong updating the book. Please try again.");
  } finally {
    togglingId.value = null;
  }
}

const editingId = ref(null);
const edit = reactive({ title: "", author: "" });
const editError = reactive({ title: "", author: "", shelf: "" });
const savingEdit = ref(false);
function startEdit(b) {
  pendingDelete.value = null;
  editingId.value = b.id;
  edit.title = b.title;
  edit.author = b.author;
  editError.title = "";
  editError.author = "";
  editError.shelf = "";
}

// AC-028/AC-029: title and author are checked locally first so a missing field never
// reaches the server; the edit is only applied once the server confirms it.
async function saveEdit(b) {
  editError.title = edit.title.trim() ? "" : "Give the book a title.";
  editError.author = edit.author.trim() ? "" : "Name the author.";
  editError.shelf = "";
  if (editError.title || editError.author) return;
  if (savingEdit.value) return;
  savingEdit.value = true;
  try {
    const { data, error } = await api.PATCH("/api/books/{id}", {
      params: { path: { id: String(b.id) } },
      body: { title: edit.title.trim(), author: edit.author.trim() },
    });
    if (error) {
      editError.shelf = error.message || "Something went wrong saving the book. Please try again.";
      return;
    }
    b.title = data.title;
    b.author = data.author;
    editingId.value = null;
    say("Saved changes to " + b.title);
  } catch {
    editError.shelf = "Something went wrong saving the book. Please try again.";
  } finally {
    savingEdit.value = false;
  }
}

const pendingDelete = ref(null);
const deletingId = ref(null);

// AC-030/AC-031/AC-032: the confirmation prompt is shown before anything is sent to the
// server; the book is only removed once the server confirms the deletion, and cancelling
// leaves the book on the shelf untouched.
async function confirmDelete(b) {
  if (deletingId.value === b.id) return;
  deletingId.value = b.id;
  try {
    const { error } = await api.DELETE("/api/books/{id}", {
      params: { path: { id: String(b.id) } },
    });
    if (error) {
      say(error.message || "Something went wrong deleting the book. Please try again.");
      return;
    }
    books.value = books.value.filter((x) => x.id !== b.id);
    pendingDelete.value = null;
    say("Deleted " + b.title);
  } catch {
    say("Something went wrong deleting the book. Please try again.");
  } finally {
    deletingId.value = null;
  }
}
</script>

<template>
  <div
    class="min-h-screen"
    :style="{
      backgroundColor: brand.backgroundColor,
      color: brand.primaryColor,
      fontFamily: brand.fontBody,
      '--tw-ring-color': brand.primaryColor,
      '--tw-ring-offset-color': brand.backgroundColor,
    }"
  >
    <div class="mx-auto w-full max-w-[640px] px-5 py-8 sm:px-6">
      <button
        type="button"
        class="-ml-2 inline-flex h-11 items-center gap-2 rounded-full px-2 text-[14px] transition-colors duration-100 ease-[cubic-bezier(0.4,0,0.2,1)] hover:opacity-70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
        :style="{ color: muted }"
        @click="navigate('shelves')"
      >
        <IconArrowLeft class="h-4 w-4" aria-hidden="true" />
        All shelves
      </button>

      <header class="mt-4">
        <h1 class="text-[20px] font-semibold tracking-tight">{{ shelf.name }}</h1>
        <p class="mt-1 text-[14px]" :style="{ color: muted, fontVariantNumeric: 'tabular-nums' }">
          {{ books.length }} of {{ MAX_BOOKS_PER_SHELF }} books
          <span class="px-2" aria-hidden="true">/</span>
          {{ readCount }} read, {{ unreadCount }} still to go
        </p>
      </header>

      <!-- capacity shelf gauge: one tick per slot -->
      <section
        class="mt-5 rounded-[12px] border p-4"
        :style="{ borderColor: line }"
        aria-labelledby="gauge-h"
      >
        <h2 id="gauge-h" class="sr-only">Shelf capacity</h2>
        <div
          class="flex h-[20px] items-end gap-[2px]"
          role="img"
          :aria-label="
            books.length +
            ' of ' +
            MAX_BOOKS_PER_SHELF +
            ' slots used on this shelf: ' +
            readCount +
            ' read, ' +
            unreadCount +
            ' not read, ' +
            freeSlots +
            ' free'
          "
        >
          <span
            v-for="s in slots"
            :key="s.i"
            class="flex-1 rounded-[1px] transition-all duration-200 ease-[cubic-bezier(0.4,0,0.2,1)] motion-reduce:transition-none"
            :style="slotStyle(s)"
          />
        </div>
        <ul
          class="mt-4 flex flex-wrap gap-x-5 gap-y-2 text-[12px]"
          :style="{ color: muted, fontVariantNumeric: 'tabular-nums' }"
        >
          <li class="flex items-center gap-2">
            <span
              class="w-[3px] rounded-[1px]"
              style="height: 14px"
              :style="{ backgroundColor: brand.primaryColor }"
              aria-hidden="true"
            />
            {{ readCount }} read
          </li>
          <li class="flex items-center gap-2">
            <span
              class="w-[3px] rounded-[1px]"
              style="height: 9px"
              :style="{ backgroundColor: lineStrong }"
              aria-hidden="true"
            />
            {{ unreadCount }} not read
          </li>
          <li class="flex items-center gap-2">
            <span
              class="w-[3px] rounded-[1px]"
              style="height: 5px"
              :style="{ backgroundColor: faint }"
              aria-hidden="true"
            />
            {{ freeSlots }} free
          </li>
        </ul>
      </section>

      <!-- add a book: the primary job on this screen -->
      <form
        class="mt-6 rounded-[12px] border p-5"
        :style="{ borderColor: lineStrong }"
        novalidate
        @submit.prevent="addBook"
      >
        <h2 class="text-[18px] font-semibold">Add a book</h2>
        <p class="mt-1 text-[14px]" :style="{ color: muted }">
          Title and author are both required. A new book starts as not read.
        </p>

        <div class="mt-5 grid gap-4 sm:grid-cols-2">
          <div>
            <Label for="book-title" class="text-[12px] font-medium">Title</Label>
            <Input
              id="book-title"
              ref="titleEl"
              v-model="form.title"
              maxlength="200"
              class="mt-1 h-11 w-full rounded-[12px] border bg-transparent px-3 text-[16px] transition-colors duration-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
              :style="{ borderColor: formError.title ? brand.primaryColor : line }"
              :aria-invalid="formError.title ? 'true' : 'false'"
              aria-describedby="book-title-error"
            />
            <p
              v-if="formError.title"
              id="book-title-error"
              class="mt-1 flex items-center gap-1 text-[12px] font-medium"
            >
              <IconAlertCircle class="h-3 w-3" aria-hidden="true" />{{ formError.title }}
            </p>
          </div>
          <div>
            <Label for="book-author" class="text-[12px] font-medium">Author</Label>
            <Input
              id="book-author"
              v-model="form.author"
              maxlength="200"
              class="mt-1 h-11 w-full rounded-[12px] border bg-transparent px-3 text-[16px] transition-colors duration-100 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
              :style="{ borderColor: formError.author ? brand.primaryColor : line }"
              :aria-invalid="formError.author ? 'true' : 'false'"
              aria-describedby="book-author-error"
            />
            <p
              v-if="formError.author"
              id="book-author-error"
              class="mt-1 flex items-center gap-1 text-[12px] font-medium"
            >
              <IconAlertCircle class="h-3 w-3" aria-hidden="true" />{{ formError.author }}
            </p>
          </div>
        </div>

        <p
          v-if="formError.shelf"
          class="mt-4 rounded-[12px] border p-3 text-[14px]"
          :style="{ borderColor: brand.primaryColor }"
          role="alert"
        >
          {{ formError.shelf }}
        </p>

        <div class="mt-5 flex flex-wrap items-center gap-4">
          <Button
            type="submit"
            :disabled="adding"
            class="inline-flex h-11 items-center gap-2 rounded-full px-5 text-[14px] font-medium transition-opacity duration-100 ease-[cubic-bezier(0.4,0,0.2,1)] hover:opacity-85 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40"
            :style="{ backgroundColor: brand.primaryColor, color: brand.backgroundColor }"
          >
            <IconPlus class="h-4 w-4" aria-hidden="true" />
            {{ adding ? "Adding..." : "Add to shelf" }}
          </Button>
          <span class="text-[12px]" :style="{ color: muted, fontVariantNumeric: 'tabular-nums' }">
            {{ isFull ? "Shelf is full" : freeSlots + " slots left on this shelf" }}
          </span>
        </div>
      </form>

      <!-- stale / failed sync -->
      <div
        v-if="syncState === 'offline'"
        class="mt-5 rounded-[12px] border p-4"
        :style="{ borderColor: lineStrong }"
        role="status"
      >
        <p class="text-[14px] font-medium">The shelf did not refresh</p>
        <p class="mt-1 text-[14px]" :style="{ color: muted }">
          The server did not answer. The books below are what we had at {{ lastSynced }}. Anything
          you add now is kept on this page.
        </p>
        <Button
          class="mt-3 inline-flex h-11 items-center rounded-full border px-4 text-[14px] font-medium transition-colors duration-100 hover:opacity-70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
          :style="{ borderColor: brand.primaryColor }"
          @click="refresh"
        >
          Try again
        </Button>
      </div>

      <!-- list -->
      <section class="mt-8" aria-labelledby="books-h">
        <div class="flex flex-wrap items-baseline justify-between gap-3">
          <h2 id="books-h" class="text-[18px] font-semibold">Books, newest first</h2>
          <button
            type="button"
            class="inline-flex h-11 items-center gap-2 rounded-full px-2 text-[12px] transition-opacity duration-100 hover:opacity-70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
            :style="{ color: muted, fontVariantNumeric: 'tabular-nums' }"
            @click="refresh"
          >
            <IconClock class="h-3 w-3" aria-hidden="true" />
            {{ syncState === "syncing" ? "Refreshing" : "Synced " + lastSynced + ", refresh" }}
          </button>
        </div>

        <div class="mt-4">
          <Tabs v-model="tab" :tabs="tabs" />
        </div>

        <!-- loading -->
        <ul v-if="phase === 'loading'" class="mt-2">
          <li v-for="n in 4" :key="n" class="border-t py-5" :style="{ borderColor: line }">
            <div class="animate-pulse motion-reduce:animate-none">
              <div class="h-[14px] w-1/2 rounded-full" :style="{ backgroundColor: faint }" />
              <div class="mt-3 h-[12px] w-1/3 rounded-full" :style="{ backgroundColor: faint }" />
            </div>
          </li>
        </ul>

        <!-- first use -->
        <div
          v-else-if="books.length === 0"
          class="mt-6 rounded-[12px] border p-6"
          :style="{ borderColor: line }"
        >
          <Empty
            title="This shelf is still bare"
            description="Add the first book with its title and author. The shelf has room for 50."
          >
            <template #action>
              <Button
                class="mt-2 inline-flex h-11 items-center gap-2 rounded-full px-5 text-[14px] font-medium focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
                :style="{ backgroundColor: brand.primaryColor, color: brand.backgroundColor }"
                @click="focusTitle"
              >
                <IconPlus class="h-4 w-4" aria-hidden="true" />
                Add the first book
              </Button>
            </template>
          </Empty>
        </div>

        <!-- no matches for the filter -->
        <div
          v-else-if="visible.length === 0"
          class="mt-6 rounded-[12px] border p-6"
          :style="{ borderColor: line }"
        >
          <Empty
            :title="
              tab === 'read' ? 'Nothing finished on this shelf yet' : 'Every book here is read'
            "
            :description="
              tab === 'read'
                ? 'When you mark a book read it moves into this view.'
                : 'Nothing is waiting on Winter reading. Add a book or look at the whole shelf.'
            "
          >
            <template #action>
              <Button
                class="mt-2 inline-flex h-11 items-center rounded-full border px-4 text-[14px] font-medium focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
                :style="{ borderColor: brand.primaryColor }"
                @click="tab = 'all'"
              >
                Show all {{ books.length }} books
              </Button>
            </template>
          </Empty>
        </div>

        <ul v-else class="mt-2">
          <li
            v-for="b in visible"
            :key="b.id"
            class="border-t py-5 transition-all duration-200 ease-[cubic-bezier(0.4,0,0.2,1)] motion-reduce:transition-none"
            :style="{ borderColor: line }"
            :class="enteringId === b.id ? 'translate-y-1 opacity-0' : 'translate-y-0 opacity-100'"
          >
            <!-- edit -->
            <form v-if="editingId === b.id" novalidate @submit.prevent="saveEdit(b)">
              <h3 class="text-[14px] font-medium">Edit book details</h3>
              <div class="mt-3 grid gap-4 sm:grid-cols-2">
                <div>
                  <Label :for="'edit-title-' + b.id" class="text-[12px] font-medium">Title</Label>
                  <Input
                    :id="'edit-title-' + b.id"
                    v-model="edit.title"
                    class="mt-1 h-11 w-full rounded-[12px] border bg-transparent px-3 text-[16px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
                    :style="{ borderColor: editError.title ? brand.primaryColor : line }"
                  />
                  <p v-if="editError.title" class="mt-1 text-[12px] font-medium">
                    {{ editError.title }}
                  </p>
                </div>
                <div>
                  <Label :for="'edit-author-' + b.id" class="text-[12px] font-medium">Author</Label>
                  <Input
                    :id="'edit-author-' + b.id"
                    v-model="edit.author"
                    class="mt-1 h-11 w-full rounded-[12px] border bg-transparent px-3 text-[16px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
                    :style="{ borderColor: editError.author ? brand.primaryColor : line }"
                  />
                  <p v-if="editError.author" class="mt-1 text-[12px] font-medium">
                    {{ editError.author }}
                  </p>
                </div>
              </div>
              <p
                v-if="editError.shelf"
                class="mt-4 rounded-[12px] border p-3 text-[14px]"
                :style="{ borderColor: brand.primaryColor }"
                role="alert"
              >
                {{ editError.shelf }}
              </p>
              <div class="mt-4 flex flex-wrap gap-3">
                <Button
                  type="submit"
                  :disabled="savingEdit"
                  class="inline-flex h-11 items-center rounded-full px-5 text-[14px] font-medium focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40"
                  :style="{ backgroundColor: brand.primaryColor, color: brand.backgroundColor }"
                >
                  {{ savingEdit ? "Saving..." : "Save changes" }}
                </Button>
                <Button
                  type="button"
                  class="inline-flex h-11 items-center rounded-full border px-4 text-[14px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
                  :style="{ borderColor: line }"
                  @click="editingId = null"
                >
                  Cancel
                </Button>
              </div>
            </form>

            <!-- delete confirmation -->
            <div v-else-if="pendingDelete === b.id">
              <p class="text-[16px] font-medium">Delete {{ b.title }} for good?</p>
              <p class="mt-1 text-[14px]" :style="{ color: muted }">
                It leaves {{ shelf.name }} straight away. There is no trash and no undo.
              </p>
              <div class="mt-4 flex flex-wrap gap-3">
                <Button
                  :disabled="deletingId === b.id"
                  class="inline-flex h-11 items-center gap-2 rounded-full px-5 text-[14px] font-medium focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40"
                  :style="{ backgroundColor: brand.primaryColor, color: brand.backgroundColor }"
                  @click="confirmDelete(b)"
                >
                  <IconTrash class="h-4 w-4" aria-hidden="true" />
                  {{ deletingId === b.id ? "Deleting..." : "Delete permanently" }}
                </Button>
                <Button
                  :disabled="deletingId === b.id"
                  class="inline-flex h-11 items-center rounded-full border px-4 text-[14px] focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40"
                  :style="{ borderColor: line }"
                  @click="pendingDelete = null"
                >
                  Keep it
                </Button>
              </div>
            </div>

            <!-- row -->
            <div v-else class="flex flex-wrap items-start justify-between gap-4">
              <div class="min-w-0 flex-1">
                <h3 class="text-[16px] font-medium">{{ b.title }}</h3>
                <p class="mt-1 text-[14px]" :style="{ color: muted }">{{ b.author }}</p>
                <p
                  class="mt-2 flex flex-wrap items-center gap-3 text-[12px]"
                  :style="{ color: muted, fontVariantNumeric: 'tabular-nums' }"
                >
                  <Badge
                    class="inline-flex items-center gap-1 rounded-full border px-2 py-[2px] text-[12px] font-medium"
                    :style="
                      b.is_read
                        ? {
                            backgroundColor: brand.primaryColor,
                            color: brand.backgroundColor,
                            borderColor: brand.primaryColor,
                          }
                        : { borderColor: lineStrong, color: brand.primaryColor }
                    "
                  >
                    <IconCheck v-if="b.is_read" class="h-3 w-3" aria-hidden="true" />
                    {{ b.is_read ? "Read" : "Not read" }}
                  </Badge>
                </p>
              </div>
              <div class="flex items-center gap-2">
                <Button
                  class="inline-flex h-11 items-center rounded-full border px-4 text-[14px] transition-colors duration-100 ease-[cubic-bezier(0.4,0,0.2,1)] hover:opacity-70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40"
                  :style="{ borderColor: lineStrong }"
                  :disabled="togglingId === b.id"
                  @click="toggleRead(b)"
                >
                  {{ b.is_read ? "Mark not read" : "Mark read" }}
                </Button>
                <Button
                  class="inline-flex h-11 w-11 items-center justify-center rounded-full border transition-colors duration-100 hover:opacity-70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
                  :style="{ borderColor: line }"
                  :aria-label="'Edit ' + b.title"
                  @click="startEdit(b)"
                >
                  <IconEdit class="h-4 w-4" aria-hidden="true" />
                </Button>
                <Button
                  class="inline-flex h-11 w-11 items-center justify-center rounded-full border transition-colors duration-100 hover:opacity-70 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2"
                  :style="{ borderColor: line }"
                  :aria-label="'Delete ' + b.title"
                  @click="
                    editingId = null;
                    pendingDelete = b.id;
                  "
                >
                  <IconTrash class="h-4 w-4" aria-hidden="true" />
                </Button>
              </div>
            </div>
          </li>
        </ul>
      </section>

      <footer class="mt-12">
        <div :style="{ borderColor: line }" class="border-t pt-5">
          <p class="text-[12px]" :style="{ color: muted }">
            book2 vue django. This shelf and its books are visible only to you.
          </p>
          <p class="mt-1 text-[12px]" :style="{ color: muted, fontVariantNumeric: 'tabular-nums' }">
            Every shelf holds up to {{ MAX_BOOKS_PER_SHELF }} books.
          </p>
        </div>
      </footer>
    </div>

    <div
      v-if="toast"
      class="fixed inset-x-0 bottom-6 mx-auto w-fit max-w-[90%] rounded-full px-5 py-3 text-[14px] transition-opacity duration-150 ease-[cubic-bezier(0.4,0,0.2,1)] motion-reduce:transition-none"
      :style="{ backgroundColor: brand.accentColor, color: brand.backgroundColor }"
      role="status"
      aria-live="polite"
    >
      {{ toast }}
    </div>
  </div>
</template>
