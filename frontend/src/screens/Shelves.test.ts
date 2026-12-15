import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { getSessionToken, setSessionToken } from "@/lib/api";

import Shelves from "./Shelves.vue";

vi.mock("@/api/client", () => ({
  api: { POST: vi.fn(), GET: vi.fn(), PATCH: vi.fn(), DELETE: vi.fn() },
}));

async function mountShelves() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/shelves", component: Shelves },
      { path: "/sign-in", component: { template: "<div>sign in</div>" } },
      { path: "/shelf-detail", component: { template: "<div>shelf detail</div>" } },
    ],
  });
  await router.push("/shelves");
  await router.isReady();
  const wrapper = mount(Shelves, { global: { plugins: [router] } });
  await flushPromises();
  return { wrapper, router };
}

function findSignOutButton(wrapper: Awaited<ReturnType<typeof mountShelves>>["wrapper"]) {
  return wrapper.findAll("button").find((b) => b.text() === "Sign out")!;
}

beforeEach(() => {
  vi.mocked(api.POST).mockReset();
  vi.mocked(api.GET).mockReset();
  vi.mocked(api.PATCH).mockReset();
  vi.mocked(api.DELETE).mockReset();
  vi.mocked(api.GET).mockResolvedValue({
    data: [],
    error: undefined,
    response: { status: 200 } as Response,
  } as never);
  window.localStorage.clear();
});

function findShelfNameInput(wrapper: Awaited<ReturnType<typeof mountShelves>>["wrapper"]) {
  return wrapper.find("#shelf-name");
}

function findCreateForm(wrapper: Awaited<ReturnType<typeof mountShelves>>["wrapper"]) {
  return wrapper.find("form");
}

describe("Shelves - view my shelves", () => {
  it("[AC-013] shows my shelves and lets me open one to view its books", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [
        { id: 1, name: "Reading now", book_count: 4 },
        { id: 2, name: "Poetry, slow reads", book_count: 0 },
      ],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const { wrapper, router } = await mountShelves();

    expect(api.GET).toHaveBeenCalledWith("/api/shelves");
    expect(wrapper.text()).toContain("Reading now");
    expect(wrapper.text()).toContain("Poetry, slow reads");

    const row = wrapper.findAll("button").find((b) => b.text().includes("Reading now"))!;
    await row.trigger("click");
    await flushPromises();

    expect(router.currentRoute.value.path).toBe("/shelf-detail");
  });

  it("[AC-014] shows an empty state inviting me to create a shelf when I have none", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const { wrapper } = await mountShelves();

    expect(wrapper.text()).toContain("Nothing on the shelves yet");
    expect(wrapper.text()).toContain(
      "Your account has no shelves. Create one above and it will show up here, newest first, ready for its first book.",
    );
  });

  it("[AC-013] shows an error and a retry when the shelves cannot be loaded", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: undefined,
      error: { code: "server_error", message: "boom" },
      response: { status: 500 } as Response,
    } as never);

    const { wrapper } = await mountShelves();

    expect(wrapper.text()).toContain("Couldn't load your shelves");

    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 3, name: "Cookbooks", book_count: 1 }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
    const retry = wrapper.findAll("button").find((b) => b.text() === "Try again")!;
    await retry.trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("Cookbooks");
  });
});

describe("Shelves - create a shelf", () => {
  it("[AC-010] creates the shelf with a 1-100 character name and it appears in the list", async () => {
    const { wrapper } = await mountShelves();
    const name = "Reading now " + crypto.randomUUID().slice(0, 8);
    vi.mocked(api.POST).mockResolvedValue({
      data: { id: 999, name, book_count: 0 },
      error: undefined,
      response: { status: 201 } as Response,
    } as never);

    await findShelfNameInput(wrapper).setValue(name);
    await findCreateForm(wrapper).trigger("submit");
    await flushPromises();

    expect(api.POST).toHaveBeenCalledWith("/api/shelves", { body: { name } });
    expect(wrapper.text()).toContain(name);
  });

  it("[AC-011] shows 'name is taken' and does not add the shelf when the name is already used", async () => {
    const { wrapper } = await mountShelves();
    const name = "Danish crime " + crypto.randomUUID().slice(0, 8);
    vi.mocked(api.POST).mockResolvedValue({
      data: undefined,
      error: { code: "shelf_name_taken", message: "Name is taken." },
      response: { status: 409 } as Response,
    } as never);

    await findShelfNameInput(wrapper).setValue(name);
    await findCreateForm(wrapper).trigger("submit");
    await flushPromises();

    expect(wrapper.text()).toContain("Name is taken.");
    expect(wrapper.text()).not.toContain('Shelf "' + name + '" created.');
  });

  it("[AC-012] shows that the name is required when the name is empty", async () => {
    const { wrapper } = await mountShelves();
    vi.mocked(api.POST).mockResolvedValue({
      data: undefined,
      error: { code: "shelf_name_required", message: "Name is required." },
      response: { status: 400 } as Response,
    } as never);

    await findShelfNameInput(wrapper).setValue("");
    await findCreateForm(wrapper).trigger("submit");
    await flushPromises();

    expect(wrapper.text()).toContain("Name is required.");
  });

  it("[AC-012] shows that the name must be at most 100 characters when it is too long", async () => {
    const { wrapper } = await mountShelves();
    const tooLong = "a".repeat(101);
    vi.mocked(api.POST).mockResolvedValue({
      data: undefined,
      error: { code: "shelf_name_too_long", message: "Name must be at most 100 characters." },
      response: { status: 400 } as Response,
    } as never);

    await findShelfNameInput(wrapper).setValue(tooLong);
    await findCreateForm(wrapper).trigger("submit");
    await flushPromises();

    expect(wrapper.text()).toContain("Name must be at most 100 characters.");
  });
});

describe("Shelves - rename a shelf", () => {
  async function openRenameForm(
    wrapper: Awaited<ReturnType<typeof mountShelves>>["wrapper"],
    shelfName: string,
  ) {
    const renameButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Rename " + shelfName)!;
    await renameButton.trigger("click");
    await flushPromises();
    return wrapper.findAll("form").find((f) => f.text().includes("New name for"))!;
  }

  beforeEach(() => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [
        { id: 1, name: "Reading now", book_count: 4 },
        { id: 2, name: "Poetry, slow reads", book_count: 0 },
      ],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
  });

  it("[AC-015] renames the shelf to a unique 1-100 character name", async () => {
    const { wrapper } = await mountShelves();
    const newName = "Winter reading " + crypto.randomUUID().slice(0, 8);
    vi.mocked(api.POST).mockReset();
    vi.mocked(api.PATCH).mockResolvedValue({
      data: { id: 1, name: newName, book_count: 4 },
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const form = await openRenameForm(wrapper, "Reading now");
    await form.find("input").setValue(newName);
    await form.trigger("submit");
    await flushPromises();

    expect(api.PATCH).toHaveBeenCalledWith("/api/shelves/{id}", {
      params: { path: { id: "1" } },
      body: { name: newName },
    });
    expect(wrapper.text()).toContain(newName);
  });

  it("[AC-016] shows 'name is taken' and does not rename when it matches another of my shelves", async () => {
    const { wrapper } = await mountShelves();
    vi.mocked(api.PATCH).mockResolvedValue({
      data: undefined,
      error: { code: "shelf_name_taken", message: "Name is taken." },
      response: { status: 409 } as Response,
    } as never);

    const form = await openRenameForm(wrapper, "Reading now");
    await form.find("input").setValue("Poetry, slow reads");
    await form.trigger("submit");
    await flushPromises();

    expect(wrapper.text()).toContain("Name is taken.");
    expect(wrapper.text()).toContain("Reading now");
  });

  it("[AC-017] shows that the name is required when renamed to an empty name", async () => {
    const { wrapper } = await mountShelves();
    vi.mocked(api.PATCH).mockResolvedValue({
      data: undefined,
      error: { code: "shelf_name_required", message: "Name is required." },
      response: { status: 400 } as Response,
    } as never);

    const form = await openRenameForm(wrapper, "Reading now");
    await form.find("input").setValue("");
    await form.trigger("submit");
    await flushPromises();

    expect(wrapper.text()).toContain("Name is required.");
  });

  it("[AC-017] shows that the name must be at most 100 characters when renamed too long", async () => {
    const { wrapper } = await mountShelves();
    const tooLong = "a".repeat(101);
    vi.mocked(api.PATCH).mockResolvedValue({
      data: undefined,
      error: { code: "shelf_name_too_long", message: "Name must be at most 100 characters." },
      response: { status: 400 } as Response,
    } as never);

    const form = await openRenameForm(wrapper, "Reading now");
    await form.find("input").setValue(tooLong);
    await form.trigger("submit");
    await flushPromises();

    expect(wrapper.text()).toContain("Name must be at most 100 characters.");
  });
});

describe("Shelves - delete a shelf", () => {
  beforeEach(() => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [
        { id: 1, name: "Reading now", book_count: 4 },
        { id: 2, name: "Poetry, slow reads", book_count: 0 },
      ],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
  });

  function findDeleteButton(
    wrapper: Awaited<ReturnType<typeof mountShelves>>["wrapper"],
    shelfName: string,
  ) {
    return wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Delete " + shelfName)!;
  }

  it("[AC-018] shows a confirmation prompt before anything is removed", async () => {
    const { wrapper } = await mountShelves();

    await findDeleteButton(wrapper, "Reading now").trigger("click");
    await flushPromises();

    const dialog = wrapper.find('[role="alertdialog"]');
    expect(dialog.exists()).toBe(true);
    expect(dialog.text()).toContain(
      'Delete "Reading now" and its 4 books? This is permanent. There is no trash and no undo.',
    );
    expect(api.DELETE).not.toHaveBeenCalled();
  });

  it("[AC-019] permanently deletes the shelf and its books once I confirm", async () => {
    const { wrapper } = await mountShelves();
    vi.mocked(api.DELETE).mockResolvedValue({
      data: undefined,
      error: undefined,
      response: { status: 204 } as Response,
    } as never);

    await findDeleteButton(wrapper, "Reading now").trigger("click");
    await flushPromises();
    const confirmButton = wrapper.findAll("button").find((b) => b.text() === "Delete shelf")!;
    await confirmButton.trigger("click");
    await flushPromises();

    expect(api.DELETE).toHaveBeenCalledWith("/api/shelves/{id}", {
      params: { path: { id: "1" } },
    });
    expect(wrapper.find('[role="alertdialog"]').exists()).toBe(false);
    expect(wrapper.text()).toContain('Shelf "Reading now" and its 4 books were deleted.');
  });

  it("[AC-020] leaves the shelf unchanged when I cancel the confirmation", async () => {
    const { wrapper } = await mountShelves();

    await findDeleteButton(wrapper, "Reading now").trigger("click");
    await flushPromises();
    const keepButton = wrapper.findAll("button").find((b) => b.text() === "Keep it")!;
    await keepButton.trigger("click");
    await flushPromises();

    expect(api.DELETE).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain("Reading now");
    expect(wrapper.find('[role="alertdialog"]').exists()).toBe(false);
  });

  it("[AC-019] shows an error and keeps the shelf when the delete fails", async () => {
    const { wrapper } = await mountShelves();
    vi.mocked(api.DELETE).mockResolvedValue({
      data: undefined,
      error: { code: "server_error", message: "boom" },
      response: { status: 500 } as Response,
    } as never);

    await findDeleteButton(wrapper, "Reading now").trigger("click");
    await flushPromises();
    const confirmButton = wrapper.findAll("button").find((b) => b.text() === "Delete shelf")!;
    await confirmButton.trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("Something went wrong deleting the shelf. Please try again.");
    expect(wrapper.text()).toContain("Reading now");
  });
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

describe("Shelves - no out-of-scope features", () => {
  it("[AC-042] has no payment/billing or file-upload feature on the shelves screen", async () => {
    const { wrapper } = await mountShelves();

    expect(wrapper.find("input[type='file']").exists()).toBe(false);
    expect(wrapper.text()).not.toMatch(
      /\b(price|pricing|billing|payment|checkout|card|invoice|subscription|upload|cover image)\b/i,
    );
  });
});

describe("Shelves - responsive layout", () => {
  it("[AC-036][AC-037] uses the shared fluid container so the layout adapts between desktop and mobile widths", async () => {
    const { wrapper } = await mountShelves();

    expect(wrapper.find(".app-container").exists()).toBe(true);
  });

  it("[AC-037] keeps the shelf search a full-width, reachable control on narrow (mobile) widths", async () => {
    const { wrapper } = await mountShelves();

    const search = wrapper.find("#shelf-filter");
    expect(search.exists()).toBe(true);
    expect(search.classes()).toContain("w-full");
    expect(search.classes()).toContain("sm:w-44");
  });

  it("[AC-036][AC-037] keeps every shelf action (sign out, rename, delete) at a touch-friendly, reachable size", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 1, name: "Reading now", book_count: 4 }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const { wrapper } = await mountShelves();

    for (const label of ["Rename Reading now", "Delete Reading now"]) {
      const action = wrapper.findAll("button").find((b) => b.attributes("aria-label") === label)!;
      expect(action.exists()).toBe(true);
      expect(action.classes().some((c) => c.includes("h-11") || c.includes("min-h-[44px]"))).toBe(
        true,
      );
    }
    expect(findSignOutButton(wrapper).classes()).toContain("h-11");
  });
});
