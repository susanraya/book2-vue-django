<script lang="ts">
import type { Router, RouteRecordRaw } from "vue-router";

import SignIn from "@/screens/SignIn.vue";
import Shelves from "@/screens/Shelves.vue";
import ShelfDetail from "@/screens/ShelfDetail.vue";
import { api } from "@/api/client";
import { clearSessionToken } from "@/lib/api";

// Screens marked bare (shown before sign-in, or hidden from the menu) render on their own.
export const routes: RouteRecordRaw[] = [
  { path: "/sign-in", component: SignIn, meta: { bare: true } },
  { path: "/shelves", component: Shelves },
  { path: "/shelf-detail", component: ShelfDetail },
  { path: "/:pathMatch(.*)*", redirect: "/sign-in" },
];

// AC-008 / NFR-002: a session that has ended (signed out, or expired) can no longer reach
// any page or data; the API refuses it with a 401, and this sends the app back to
// sign-in whichever screen happened to be open when that arrived. Registered once, at
// module load, against the single shared client; `appRouter` is filled in by the app
// instance below once its router exists.
let appRouter: Router | null = null;

api.use({
  onResponse({ response }) {
    if (response.status === 401) {
      clearSessionToken();
      if (appRouter && appRouter.currentRoute.value.path !== "/sign-in") {
        void appRouter.push("/sign-in");
      }
    }
    return response;
  },
});
</script>

<script setup lang="ts">
import { computed } from "vue";
import { RouterLink, RouterView, useRoute, useRouter } from "vue-router";
import { getSessionToken } from "@/lib/api";

const route = useRoute();
const router = useRouter();
const bare = computed(() => route.meta.bare === true);

appRouter = router;

// AC-008: reaching any page without a live session sends the visitor to sign-in instead.
// Covers the route the app was mounted on (checked right away) as well as every
// navigation afterwards (checked by the guard).
if (!bare.value && !getSessionToken()) {
  void router.replace("/sign-in");
}
router.beforeEach((to) => {
  if (to.meta.bare === true) return true;
  if (!getSessionToken()) return { path: "/sign-in" };
  return true;
});

function linkClass(path: string): string {
  const active = path === "/" ? route.path === "/" : route.path.startsWith(path);
  return [
    "flex items-center gap-2 rounded-[var(--brand-radius)] px-3 py-2 text-sm font-medium transition-colors",
    active ? "bg-[var(--brand-hover)] text-[var(--brand-fg)]" : "text-[var(--brand-fg-muted)]",
  ].join(" ");
}
</script>

<template>
  <RouterView v-if="bare" />
  <div v-else class="flex min-h-screen">
    <aside
      class="w-56 shrink-0 border-r p-4"
      style="background-color: var(--brand-surface); border-color: var(--brand-border)"
    >
      <p class="mb-4 px-3 text-sm font-semibold" style="font-family: var(--brand-font-heading)">
        {{ "book2 vue django" }}
      </p>
      <nav aria-label="App menu" class="flex flex-col gap-1">
        <RouterLink to="/shelves" :class="linkClass('/shelves')">
          {{ "My shelves" }}
        </RouterLink>
        <RouterLink to="/shelf-detail" :class="linkClass('/shelf-detail')">
          {{ "Shelf books" }}
        </RouterLink>
      </nav>
    </aside>
    <main class="flex-1 overflow-auto">
      <RouterView />
    </main>
  </div>
</template>
