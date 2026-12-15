import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { getSessionToken, setSessionToken } from "@/lib/api";

import Shelves from "./Shelves.vue";

vi.mock("@/api/client", () => ({
  api: { POST: vi.fn() },
}));

async function mountShelves() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/shelves", component: Shelves },
      { path: "/sign-in", component: { template: "<div>sign in</div>" } },
    ],
  });
  await router.push("/shelves");
  await router.isReady();
  const wrapper = mount(Shelves, { global: { plugins: [router] } });
  return { wrapper, router };
}

function findSignOutButton(wrapper: Awaited<ReturnType<typeof mountShelves>>["wrapper"]) {
  return wrapper.findAll("button").find((b) => b.text() === "Sign out")!;
}

beforeEach(() => {
  vi.mocked(api.POST).mockReset();
  window.localStorage.clear();
});

describe("Shelves - sign out", () => {
  it("[AC-007] ends the session and returns to the sign-in page on success", async () => {
    const token = crypto.randomUUID();
    setSessionToken(token);
    vi.mocked(api.POST).mockResolvedValue({
      data: { signed_out: true },
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const { wrapper, router } = await mountShelves();

    await findSignOutButton(wrapper).trigger("click");
    await flushPromises();

    expect(api.POST).toHaveBeenCalledWith("/api/auth/signout", { body: { token } });
    expect(getSessionToken()).toBeNull();
    expect(router.currentRoute.value.path).toBe("/sign-in");
  });

  it("[AC-007] still ends the local session and returns to sign-in when the server call fails", async () => {
    setSessionToken(crypto.randomUUID());
    vi.mocked(api.POST).mockRejectedValue(new Error("network down"));

    const { wrapper, router } = await mountShelves();

    await findSignOutButton(wrapper).trigger("click");
    await flushPromises();

    expect(getSessionToken()).toBeNull();
    expect(router.currentRoute.value.path).toBe("/sign-in");
  });
});
