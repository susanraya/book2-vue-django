import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { api } from "@/api/client";
import { getSessionToken } from "@/lib/api";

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
  window.localStorage.clear();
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

describe("SignIn - sign in", () => {
  it("[AC-004] signs in and stores the session on success", async () => {
    const addr = `member-${crypto.randomUUID()}@example.com`;
    const password = uniquePassword();
    const token = crypto.randomUUID();
    vi.mocked(api.POST).mockResolvedValue({
      data: { token },
      error: undefined,
      response: { status: 200 } as Response,
    } as never);

    const wrapper = await mountSignIn();

    await wrapper.find("#email").setValue(addr);
    await wrapper.find("#password").setValue(password);
    await wrapper.find("form").trigger("submit.prevent");
    await flushPromises();

    expect(api.POST).toHaveBeenCalledWith("/api/auth/signin", {
      body: { email: addr, password },
    });
    expect(wrapper.text()).toContain("Signed in");
    expect(wrapper.text()).toContain(addr);
    expect(getSessionToken()).toBe(token);
  });

  it("[AC-005] shows a single generic invalid-credentials message on failure, without revealing the email", async () => {
    const addr = `wrong-${crypto.randomUUID()}@example.com`;
    const password = uniquePassword();
    vi.mocked(api.POST).mockResolvedValue({
      data: undefined,
      error: {
        code: "invalid_credentials",
        message: "That email and password do not match an account.",
      },
      response: { status: 401 } as Response,
    } as never);

    const wrapper = await mountSignIn();

    await wrapper.find("#email").setValue(addr);
    await wrapper.find("#password").setValue(password);
    await wrapper.find("form").trigger("submit.prevent");
    await flushPromises();

    expect(wrapper.text()).toContain("That email and password do not match an account.");
    expect(wrapper.text()).not.toContain("Signed in");
    expect(wrapper.text()).not.toMatch(/registered|does not exist|no account/i);
    expect(getSessionToken()).toBeNull();
  });

  it("[AC-006] offers no password-reset or verification-email option anywhere on the screen", async () => {
    const wrapper = await mountSignIn();

    const html = wrapper.html();
    expect(html).not.toMatch(/reset.{0,20}password|forgot.{0,20}password.{0,30}(link|reset)/i);
    expect(wrapper.findAll("a, button").length).toBeGreaterThan(0);
    for (const el of [...wrapper.findAll("a"), ...wrapper.findAll("button")]) {
      const text = el.text().toLowerCase();
      expect(text).not.toContain("reset");
      expect(text).not.toContain("verify");
      expect(text).not.toContain("verification");
    }
    expect(wrapper.text()).toContain("This version sends no email, so there is no reset link.");
  });

  it("[AC-042] has no payment/billing or file-upload feature on the sign-in/create-account screen", async () => {
    const wrapper = await mountSignIn();
    await goToSignup(wrapper);

    expect(wrapper.find("input[type='file']").exists()).toBe(false);
    expect(wrapper.text()).not.toMatch(
      /\b(price|pricing|billing|payment|checkout|card number|invoice|subscription|upload|cover image)\b/i,
    );
  });
});

describe("SignIn - responsive layout", () => {
  it("[AC-036][AC-037] uses the shared fluid container so the layout adapts between desktop and mobile widths", async () => {
    const wrapper = await mountSignIn();

    expect(wrapper.find(".app-container").exists()).toBe(true);
  });

  it("[AC-036][AC-037] keeps the email and password fields and the submit action touch-friendly and reachable", async () => {
    const wrapper = await mountSignIn();

    for (const id of ["#email", "#password"]) {
      const field = wrapper.find(id);
      expect(field.exists()).toBe(true);
      expect(field.classes()).toContain("h-11");
    }
    const submit = wrapper.find("form button[type='submit']");
    expect(submit.exists()).toBe(true);
    expect(submit.classes()).toContain("h-11");
    expect(submit.classes()).toContain("w-full");
  });
});
