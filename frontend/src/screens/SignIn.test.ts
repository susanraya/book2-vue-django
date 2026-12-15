import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";

import SignIn from "./SignIn.vue";

vi.mock("@/api/client", () => ({
  api: { POST: vi.fn() },
}));

async function mountSignIn() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: "/sign-in", component: SignIn },
      { path: "/shelves", component: { template: "<div>shelves</div>" } },
    ],
  });
  await router.push("/sign-in");
  await router.isReady();
  const wrapper = mount(SignIn, { global: { plugins: [router] } });
  await flushPromises();
  return wrapper;
}

async function goToSignup(wrapper: Awaited<ReturnType<typeof mountSignIn>>) {
  await wrapper.find("#tab-signup").trigger("click");
  await flushPromises();
}

function uniquePassword() {
  return crypto.randomUUID().replace(/-/g, "").slice(0, 16);
}

beforeEach(() => {
  vi.mocked(api.POST).mockReset();
});

describe("SignIn - create account", () => {
  it("[AC-001] creates the account and shows it is signed in on success", async () => {
    const addr = `new-${crypto.randomUUID()}@example.com`;
    const password = uniquePassword();
    vi.mocked(api.POST).mockResolvedValue({
      data: { email: addr },
      error: undefined,
      response: { status: 201 } as Response,
    } as never);

    const wrapper = await mountSignIn();
    await goToSignup(wrapper);

    await wrapper.find("#email").setValue(addr);
    await wrapper.find("#password").setValue(password);
    await wrapper.find("form").trigger("submit.prevent");
    await flushPromises();

    expect(api.POST).toHaveBeenCalledWith("/api/auth/signup", {
      body: { email: addr, password },
    });
    expect(wrapper.text()).toContain("Account created");
    expect(wrapper.text()).toContain(addr);
  });

  it("[AC-002] tells the visitor the email is already registered and does not create the account", async () => {
    const addr = `taken-${crypto.randomUUID()}@example.com`;
    const password = uniquePassword();
    vi.mocked(api.POST).mockResolvedValue({
      data: undefined,
      error: { code: "email_taken", message: "That email is already registered." },
      response: { status: 409 } as Response,
    } as never);

    const wrapper = await mountSignIn();
    await goToSignup(wrapper);

    await wrapper.find("#email").setValue(addr);
    await wrapper.find("#password").setValue(password);
    await wrapper.find("form").trigger("submit.prevent");
    await flushPromises();

    expect(wrapper.text()).toContain("That email is already registered.");
    expect(wrapper.text()).not.toContain("Account created");
  });

  it("[AC-003] tells the visitor to correct a missing email, without calling the API", async () => {
    const password = uniquePassword();
    const wrapper = await mountSignIn();
    await goToSignup(wrapper);

    await wrapper.find("#password").setValue(password);
    await wrapper.find("form").trigger("submit.prevent");
    await flushPromises();

    expect(wrapper.text()).toContain("Enter the email you use for this bookshelf.");
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("[AC-003] tells the visitor a malformed email is not complete, without calling the API", async () => {
    const password = uniquePassword();
    const wrapper = await mountSignIn();
    await goToSignup(wrapper);

    await wrapper.find("#email").setValue("not-an-email");
    await wrapper.find("#password").setValue(password);
    await wrapper.find("form").trigger("submit.prevent");
    await flushPromises();

    expect(wrapper.text()).toContain(
      "That is not a complete email address. Check for a missing @ or domain.",
    );
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("[AC-003] tells the visitor to correct a missing password, without calling the API", async () => {
    const addr = `missing-pw-${crypto.randomUUID()}@example.com`;
    const wrapper = await mountSignIn();
    await goToSignup(wrapper);

    await wrapper.find("#email").setValue(addr);
    await wrapper.find("form").trigger("submit.prevent");
    await flushPromises();

    expect(wrapper.text()).toContain("Enter your password.");
    expect(api.POST).not.toHaveBeenCalled();
  });

  it("[AC-003] surfaces a validation message the server returns", async () => {
    const addr = `srv-${crypto.randomUUID()}@example.com`;
    const password = uniquePassword();
    vi.mocked(api.POST).mockResolvedValue({
      data: undefined,
      error: { code: "invalid", message: "Enter a complete email address." },
      response: { status: 400 } as Response,
    } as never);

    const wrapper = await mountSignIn();
    await goToSignup(wrapper);

    await wrapper.find("#email").setValue(addr);
    await wrapper.find("#password").setValue(password);
    await wrapper.find("form").trigger("submit.prevent");
    await flushPromises();

    expect(wrapper.text()).toContain("Enter a complete email address.");
    expect(wrapper.text()).not.toContain("Account created");
  });
});
