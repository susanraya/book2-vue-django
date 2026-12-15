import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";

import ShelfDetail from "./ShelfDetail.vue";

vi.mock("@/api/client", () => ({
  api: { POST: vi.fn(), GET: vi.fn(), PATCH: vi.fn(), DELETE: vi.fn() },
}));

async function mountShelfDetail() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/shelf-detail", component: ShelfDetail },
      { path: "/shelves", component: { template: "<div>shelves</div>" } },
    ],
  });
  await router.push("/shelf-detail");
  await router.isReady();
  const wrapper = mount(ShelfDetail, { global: { plugins: [router] } });
  await flushPromises();
  return wrapper;
}

function findAddForm(wrapper: Awaited<ReturnType<typeof mountShelfDetail>>) {
  return wrapper.findAll("form").find((f) => f.text().includes("Add a book"))!;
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
});

describe("ShelfDetail - no out-of-scope features", () => {
  it("[AC-042] has no file/cover-image upload input on the shelf books screen", async () => {
    const wrapper = await mountShelfDetail();

    expect(wrapper.find("input[type='file']").exists()).toBe(false);
  });

  it("[AC-042] has no payment/billing or email feature anywhere on the shelf books screen", async () => {
    const wrapper = await mountShelfDetail();

    expect(wrapper.text()).not.toMatch(
      /\b(price|pricing|billing|payment|checkout|card|invoice|subscription|upload|cover image|email)\b/i,
    );
  });
});

describe("ShelfDetail - shelf books list", () => {
  it("[AC-024] lists the shelf's books newest-first with title, author and read status", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [
        { id: 3, title: "Piranesi", author: "Susanna Clarke", is_read: false },
        { id: 2, title: "The Overstory", author: "Richard Powers", is_read: true },
        { id: 1, title: "Shuggie Bain", author: "Douglas Stuart", is_read: false },
      ],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();

    expect(api.GET).toHaveBeenCalledWith("/api/shelves/{id}/books", {
      params: { path: { id: "4" } },
    });
    const titles = wrapper
      .findAll("h3")
      .map((h) => h.text())
      .filter((t) => ["Piranesi", "The Overstory", "Shuggie Bain"].includes(t));
    expect(titles).toEqual(["Piranesi", "The Overstory", "Shuggie Bain"]);
    expect(wrapper.text()).toContain("Susanna Clarke");
    expect(wrapper.text()).toContain("Richard Powers");
    expect(wrapper.text()).toContain("Shuggie Bain");
    expect(wrapper.text()).toContain("Not read");
    expect(wrapper.text()).toContain("Read");
  });

  it("[AC-025] shows an empty-state invite to add a book when the shelf has no books", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();

    expect(wrapper.text()).toContain("This shelf is still bare");
    expect(wrapper.text()).toContain("Add the first book");
  });
});

describe("ShelfDetail - add a book", () => {
  it("[AC-021] adds a book with a title and author and it defaults to not read", async () => {
    const wrapper = await mountShelfDetail();
    const title = "Piranesi " + crypto.randomUUID().slice(0, 8);
    const author = "Susanna Clarke " + crypto.randomUUID().slice(0, 8);
    vi.mocked(api.POST).mockResolvedValue({
      data: { id: 4242, title, author, is_read: false },
      error: undefined,
      response: { status: 201 } as Response,
    } as never);

    const form = findAddForm(wrapper);
    await form.find("#book-title").setValue(title);
    await form.find("#book-author").setValue(author);
    await form.trigger("submit");
    await flushPromises();

    expect(api.POST).toHaveBeenCalledWith("/api/shelves/{id}/books", {
      params: { path: { id: "4" } },
      body: { title, author },
    });
    expect(wrapper.text()).toContain(title);
    expect(wrapper.text()).toContain(author);
    expect(wrapper.text()).toContain("Not read");
  });

  it("[AC-022] does not add the book and tells me both title and author are required when the title is missing", async () => {
    const wrapper = await mountShelfDetail();
    const author = "Some Author " + crypto.randomUUID().slice(0, 8);

    const form = findAddForm(wrapper);
    await form.find("#book-title").setValue("");
    await form.find("#book-author").setValue(author);
    await form.trigger("submit");
    await flushPromises();

    expect(api.POST).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain("Give the book a title.");
    expect(wrapper.text()).not.toContain(author);
  });

  it("[AC-022] does not add the book and tells me both title and author are required when the author is missing", async () => {
    const wrapper = await mountShelfDetail();
    const title = "Some Title " + crypto.randomUUID().slice(0, 8);

    const form = findAddForm(wrapper);
    await form.find("#book-title").setValue(title);
    await form.find("#book-author").setValue("");
    await form.trigger("submit");
    await flushPromises();

    expect(api.POST).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain("Name the author.");
    expect(wrapper.text()).not.toContain(title);
  });

  it("[AC-023] does not add the book and tells me the shelf is full when the server reports it is full", async () => {
    const wrapper = await mountShelfDetail();
    const title = "One Too Many " + crypto.randomUUID().slice(0, 8);
    const author = "Some Author " + crypto.randomUUID().slice(0, 8);
    vi.mocked(api.POST).mockResolvedValue({
      data: undefined,
      error: { code: "shelf_full", message: "This shelf is full." },
      response: { status: 409 } as Response,
    } as never);

    const form = findAddForm(wrapper);
    await form.find("#book-title").setValue(title);
    await form.find("#book-author").setValue(author);
    await form.trigger("submit");
    await flushPromises();

    expect(wrapper.text()).toContain("This shelf is full.");
    expect(wrapper.text()).not.toContain(title);
  });
});

describe("ShelfDetail - edit title and author", () => {
  it("[AC-028] saves a new title and author when both are provided", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 11, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
    const newTitle = "Piranesi, Revised " + crypto.randomUUID().slice(0, 8);
    const newAuthor = "Susanna M. Clarke " + crypto.randomUUID().slice(0, 8);
    vi.mocked(api.PATCH).mockResolvedValue({
      data: { id: 11, title: newTitle, author: newAuthor, is_read: false },
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    const editButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Edit Piranesi")!;
    await editButton.trigger("click");

    await wrapper.find("#edit-title-11").setValue(newTitle);
    await wrapper.find("#edit-author-11").setValue(newAuthor);
    const form = wrapper.findAll("form").find((f) => f.text().includes("Edit book details"))!;
    await form.trigger("submit");
    await flushPromises();

    expect(api.PATCH).toHaveBeenCalledWith("/api/books/{id}", {
      params: { path: { id: "11" } },
      body: { title: newTitle, author: newAuthor },
    });
    expect(wrapper.text()).toContain(newTitle);
    expect(wrapper.text()).toContain(newAuthor);
    expect(wrapper.text()).toContain("Saved changes to " + newTitle);
  });

  it("[AC-029] rejects saving and tells me a title is required when the title is left empty", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 12, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    const editButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Edit Piranesi")!;
    await editButton.trigger("click");

    await wrapper.find("#edit-title-12").setValue("");
    const form = wrapper.findAll("form").find((f) => f.text().includes("Edit book details"))!;
    await form.trigger("submit");
    await flushPromises();

    expect(api.PATCH).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain("Give the book a title.");
    expect((wrapper.find("#edit-author-12").element as HTMLInputElement).value).toBe(
      "Susanna Clarke",
    );
  });

  it("[AC-029] rejects saving and tells me an author is required when the author is left empty", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 13, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    const editButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Edit Piranesi")!;
    await editButton.trigger("click");

    await wrapper.find("#edit-author-13").setValue("");
    const form = wrapper.findAll("form").find((f) => f.text().includes("Edit book details"))!;
    await form.trigger("submit");
    await flushPromises();

    expect(api.PATCH).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain("Name the author.");
    expect((wrapper.find("#edit-title-13").element as HTMLInputElement).value).toBe("Piranesi");
  });

  it("[AC-028] leaves the book unchanged and shows the server's error when saving the edit fails", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 14, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
    vi.mocked(api.PATCH).mockResolvedValue({
      data: undefined,
      error: { code: "not_found", message: "Something went wrong saving the book." },
      response: { status: 404 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    const editButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Edit Piranesi")!;
    await editButton.trigger("click");

    await wrapper.find("#edit-title-14").setValue("New Title " + crypto.randomUUID().slice(0, 8));
    const form = wrapper.findAll("form").find((f) => f.text().includes("Edit book details"))!;
    await form.trigger("submit");
    await flushPromises();

    expect(wrapper.text()).toContain("Something went wrong saving the book.");
    expect((wrapper.find("#edit-author-14").element as HTMLInputElement).value).toBe(
      "Susanna Clarke",
    );
  });
});

describe("ShelfDetail - toggle read status", () => {
  it("[AC-026] marks a not-read book as read and shows the new status", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 7, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
    vi.mocked(api.PATCH).mockResolvedValue({
      data: { id: 7, title: "Piranesi", author: "Susanna Clarke", is_read: true },
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    expect(wrapper.text()).toContain("Not read");

    const button = wrapper.findAll("button").find((b) => b.text() === "Mark read")!;
    await button.trigger("click");
    await flushPromises();

    expect(api.PATCH).toHaveBeenCalledWith("/api/books/{id}", {
      params: { path: { id: "7" } },
      body: { is_read: true },
    });
    expect(wrapper.text()).toContain("Read");
    expect(wrapper.text()).toContain("Piranesi is marked read");
  });

  it("[AC-027] marks a read book as not-read and shows the new status", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 8, title: "The Overstory", author: "Richard Powers", is_read: true }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
    vi.mocked(api.PATCH).mockResolvedValue({
      data: { id: 8, title: "The Overstory", author: "Richard Powers", is_read: false },
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    expect(wrapper.text()).toContain("Read");

    const button = wrapper.findAll("button").find((b) => b.text() === "Mark not read")!;
    await button.trigger("click");
    await flushPromises();

    expect(api.PATCH).toHaveBeenCalledWith("/api/books/{id}", {
      params: { path: { id: "8" } },
      body: { is_read: false },
    });
    expect(wrapper.text()).toContain("Not read");
    expect(wrapper.text()).toContain("The Overstory is back on the to-read list");
  });

  it("[AC-026] leaves the status unchanged when the server rejects the toggle", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 9, title: "Shuggie Bain", author: "Douglas Stuart", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
    vi.mocked(api.PATCH).mockResolvedValue({
      data: undefined,
      error: { code: "not_found", message: "Something went wrong updating the book." },
      response: { status: 404 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();

    const button = wrapper.findAll("button").find((b) => b.text() === "Mark read")!;
    await button.trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("Not read");
    expect(wrapper.findAll("button").some((b) => b.text() === "Mark read")).toBe(true);
    expect(wrapper.text()).toContain("Something went wrong updating the book.");
  });
});

describe("ShelfDetail - delete a book", () => {
  it("[AC-030] shows a confirmation prompt before removing the book", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 21, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    const deleteButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Delete Piranesi")!;
    await deleteButton.trigger("click");

    expect(api.DELETE).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain("Delete Piranesi for good?");
    expect(wrapper.text()).toContain("Piranesi");
    expect(wrapper.text()).toContain("Delete permanently");
    expect(wrapper.text()).toContain("Keep it");
  });

  it("[AC-031] permanently removes the book from the shelf when I confirm", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 22, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
    vi.mocked(api.DELETE).mockResolvedValue({
      data: { deleted: true },
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    const deleteButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Delete Piranesi")!;
    await deleteButton.trigger("click");

    const confirmButton = wrapper.findAll("button").find((b) => b.text() === "Delete permanently")!;
    await confirmButton.trigger("click");
    await flushPromises();

    expect(api.DELETE).toHaveBeenCalledWith("/api/books/{id}", {
      params: { path: { id: "22" } },
    });
    expect(wrapper.findAll("h3").some((h) => h.text() === "Piranesi")).toBe(false);
    expect(wrapper.text()).toContain("Deleted Piranesi");
  });

  it("[AC-032] keeps the book on the shelf when I cancel the confirmation", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 23, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    const deleteButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Delete Piranesi")!;
    await deleteButton.trigger("click");

    const cancelButton = wrapper.findAll("button").find((b) => b.text() === "Keep it")!;
    await cancelButton.trigger("click");
    await flushPromises();

    expect(api.DELETE).not.toHaveBeenCalled();
    expect(wrapper.text()).toContain("Piranesi");
    expect(wrapper.text()).not.toContain("Delete Piranesi for good?");
  });

  it("[AC-031] leaves the book on the shelf and shows the server's error when deletion fails", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 24, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);
    vi.mocked(api.DELETE).mockResolvedValue({
      data: undefined,
      error: { code: "not_found", message: "Something went wrong deleting the book." },
      response: { status: 404 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();
    const deleteButton = wrapper
      .findAll("button")
      .find((b) => b.attributes("aria-label") === "Delete Piranesi")!;
    await deleteButton.trigger("click");

    const confirmButton = wrapper.findAll("button").find((b) => b.text() === "Delete permanently")!;
    await confirmButton.trigger("click");
    await flushPromises();

    expect(wrapper.text()).toContain("Piranesi");
    expect(wrapper.text()).toContain("Something went wrong deleting the book.");
  });
});

describe("ShelfDetail - responsive layout", () => {
  it("[AC-036][AC-037] uses the shared fluid container so the layout adapts between desktop and mobile widths", async () => {
    const wrapper = await mountShelfDetail();

    expect(wrapper.find(".app-container").exists()).toBe(true);
  });

  it("[AC-036][AC-037] keeps the title/author fields and every book action touch-friendly and reachable", async () => {
    vi.mocked(api.GET).mockResolvedValue({
      data: [{ id: 1, title: "Piranesi", author: "Susanna Clarke", is_read: false }],
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountShelfDetail();

    for (const id of ["#book-title", "#book-author"]) {
      const field = wrapper.find(id);
      expect(field.exists()).toBe(true);
      expect(field.classes()).toContain("h-11");
    }
    for (const label of ["Edit Piranesi", "Delete Piranesi"]) {
      const action = wrapper.findAll("button").find((b) => b.attributes("aria-label") === label)!;
      expect(action.exists()).toBe(true);
      expect(action.classes()).toContain("h-11");
    }
  });
});
