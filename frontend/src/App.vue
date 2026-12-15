<script lang="ts">
import type { RouteRecordRaw } from "vue-router";

import SignIn from "@/screens/SignIn.vue";
import Shelves from "@/screens/Shelves.vue";
import ShelfDetail from "@/screens/ShelfDetail.vue";

// Screens marked bare (shown before sign-in, or hidden from the menu) render on their own.
export const routes: RouteRecordRaw[] = [
  { path: "/sign-in", component: SignIn, meta: { bare: true } },
  { path: "/shelves", component: Shelves },
  { path: "/shelf-detail", component: ShelfDetail },
  { path: "/:pathMatch(.*)*", redirect: "/sign-in" },
];
</script>

<script setup lang="ts">
import { computed } from "vue";
import { RouterLink, RouterView, useRoute } from "vue-router";

const route = useRoute();
const bare = computed(() => route.meta.bare === true);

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
