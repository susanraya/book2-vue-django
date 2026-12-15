import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it } from "vitest";

import { setSessionToken } from "@/lib/api";

import App, { routes } from "./App.vue";

beforeEach(() => {
  window.localStorage.clear();
});

describe("App", () => {
  it("renders a screen inside the app shell and shows its menu", async () => {
    setSessionToken(crypto.randomUUID());
    const router = createRouter({ history: createMemoryHistory(), routes });
    await router.push("/shelves");
    await router.isReady();
    const wrapper = mount(App, { global: { plugins: [router] } });
    await flushPromises();
    expect(wrapper.text()).toContain("My shelves");
  });

  it("[AC-008] sends a visitor with no session to sign-in instead of a page", async () => {
    const router = createRouter({ history: createMemoryHistory(), routes });
    await router.push("/shelves");
    await router.isReady();
    const wrapper = mount(App, { global: { plugins: [router] } });
    await flushPromises();
    expect(router.currentRoute.value.path).toBe("/sign-in");
    expect(wrapper.text()).not.toContain("My shelves");
  });

  it("[AC-009] redirects a signed-out visitor opening the app root to sign-in with no shelf or book content", async () => {
    const router = createRouter({ history: createMemoryHistory(), routes });
    await router.push("/");
    await router.isReady();
    const wrapper = mount(App, { global: { plugins: [router] } });
    await flushPromises();
    expect(router.currentRoute.value.path).toBe("/sign-in");
    expect(wrapper.text()).not.toContain("My shelves");
    expect(wrapper.text()).not.toContain("Shelf books");
  });

  it("[AC-009] redirects a signed-out visitor requesting a shelves/books page directly to sign-in with no shelf or book content", async () => {
    const router = createRouter({ history: createMemoryHistory(), routes });
    await router.push("/shelf-detail");
    await router.isReady();
    const wrapper = mount(App, { global: { plugins: [router] } });
    await flushPromises();
    expect(router.currentRoute.value.path).toBe("/sign-in");
    expect(wrapper.text()).not.toContain("My shelves");
    expect(wrapper.text()).not.toContain("Shelf books");
  });

  it("[AC-009] lets a signed-in visitor reach a shelves/books page directly", async () => {
    setSessionToken(crypto.randomUUID());
    const router = createRouter({ history: createMemoryHistory(), routes });
    await router.push("/shelf-detail");
    await router.isReady();
    const wrapper = mount(App, { global: { plugins: [router] } });
    await flushPromises();
    expect(router.currentRoute.value.path).toBe("/shelf-detail");
    expect(wrapper.text()).toContain("Shelf books");
  });
});
