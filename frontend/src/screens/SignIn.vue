<script setup>
import { ref, reactive, computed, onMounted, nextTick } from "vue";
import { Button, Input, Label } from "@/lib/ui";
import { Icons } from "@/lib/icons";
import { brand } from "@/lib/brand";
import { useNavigate } from "@/lib/navigate";
import { api } from "@/api/client";
import { setSessionToken } from "@/lib/api";

const { IconX, IconAlertCircle, IconCheckCircle } = Icons;
const navigate = useNavigate();

/* Sign in or create account - book2 vue django */

function rgba(hex, a) {
  const h = hex.replace("#", "");
  const f =
    h.length === 3
      ? h
          .split("")
          .map((c) => c + c)
          .join("")
      : h;
  const n = parseInt(f, 16);
  return `rgba(${(n >> 16) & 255}, ${(n >> 8) & 255}, ${n & 255}, ${a})`;
}

const hairline = rgba(brand.neutralColor, 0.32);
const tint = rgba(brand.neutralColor, 0.07);
const ring = {
  "--tw-ring-color": brand.primaryColor,
  "--tw-ring-offset-color": brand.backgroundColor,
};
const fieldBase =
  "mt-1.5 h-11 w-full rounded-[12px] border bg-transparent px-2.5 text-[16px] outline-none transition-colors duration-150 ease-[cubic-bezier(0.4,0,0.2,1)] focus-visible:ring-2 focus-visible:ring-offset-2";

/* Accounts that already exist in this demo database */
const registered = ref([
  "susan.raya@quorq.ai",
  "marta.oyelaran@hey.com",
  "tomas.lindqvist@fastmail.com",
]);
const rememberedEmail = "susan.raya@quorq.ai";
const lastSeen = "12 Dec 2026";

const modes = [
  { key: "signin", label: "Sign in" },
  { key: "signup", label: "Create account" },
];
const mode = ref("signin");
const email = ref("");
const password = ref("");
const errors = reactive({ email: "", password: "", form: "" });
const status = ref("idle"); /* idle | loading | success */
const attempts = ref(0);
const takenEmail = ref("");
const doneAs = ref("");
const doneMode = ref("signin");
const showNotice = ref(true);
const mounted = ref(false);

onMounted(() => {
  mounted.value = true;
});

const spines = [
  { w: 6, h: 20, o: 1 },
  { w: 4, h: 10, o: 0.55 },
  { w: 8, h: 20, o: 0.8 },
  { w: 4, h: 6, o: 0.35 },
  { w: 6, h: 10, o: 0.65 },
  { w: 8, h: 20, o: 0.45 },
  { w: 4, h: 8, o: 0.8 },
];

const heading = computed(() => (mode.value === "signin" ? "Sign in" : "Create your account"));
const subhead = computed(() =>
  mode.value === "signin"
    ? "Your shelves and the books on them, open to you alone."
    : "One email, one password. That is the whole sign up.",
);
const submitLabel = computed(() => {
  if (status.value === "loading")
    return mode.value === "signin" ? "Signing you in" : "Creating your account";
  return mode.value === "signin" ? "Sign in" : "Create account";
});

function clearErrors() {
  errors.email = "";
  errors.password = "";
  errors.form = "";
  takenEmail.value = "";
}

function setMode(key, keepEmail = true) {
  if (mode.value === key) return;
  mode.value = key;
  clearErrors();
  password.value = "";
  if (!keepEmail) email.value = "";
}

function onTabKey(dir) {
  const i = modes.findIndex((m) => m.key === mode.value);
  const next = modes[(i + dir + modes.length) % modes.length];
  setMode(next.key);
  nextTick(() => {
    const el = document.getElementById("tab-" + next.key);
    if (el) el.focus();
  });
}

function focusField(id) {
  nextTick(() => {
    const el = document.getElementById(id);
    if (el) el.focus();
  });
}

async function submit() {
  if (status.value === "loading") return;
  clearErrors();
  const addr = email.value.trim();

  if (!addr) errors.email = "Enter the email you use for this bookshelf.";
  else if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(addr))
    errors.email = "That is not a complete email address. Check for a missing @ or domain.";

  if (!password.value) errors.password = "Enter your password.";
  else if (mode.value === "signup" && password.value.length < 8)
    errors.password = "Use at least 8 characters.";

  if (errors.email) return focusField("email");
  if (errors.password) return focusField("password");

  status.value = "loading";

  if (mode.value === "signup") {
    try {
      const { data, error, response } = await api.POST("/api/auth/signup", {
        body: { email: addr, password: password.value },
      });
      if (data) {
        registered.value.push(data.email.toLowerCase());
        doneAs.value = data.email;
        doneMode.value = "signup";
        status.value = "success";
        return;
      }
      status.value = "idle";
      if (response.status === 409) {
        takenEmail.value = addr;
        errors.email = error?.message || "That email is already registered.";
        focusField("email");
      } else {
        errors.form =
          error?.message || "That email or password could not be used. Check them and try again.";
        focusField("email");
      }
    } catch {
      status.value = "idle";
      errors.form = "Something went wrong talking to the server. Try again.";
    }
    return;
  }

  try {
    const { data, error } = await api.POST("/api/auth/signin", {
      body: { email: addr, password: password.value },
    });
    if (data) {
      setSessionToken(data.token);
      doneAs.value = addr;
      doneMode.value = "signin";
      status.value = "success";
    } else {
      attempts.value += 1;
      status.value = "idle";
      errors.form = error?.message || "That email and password do not match an account.";
      focusField("password");
    }
  } catch {
    status.value = "idle";
    errors.form = "Something went wrong talking to the server. Try again.";
  }
}

function startOver() {
  status.value = "idle";
  email.value = "";
  password.value = "";
  attempts.value = 0;
  clearErrors();
  mode.value = "signin";
}

function useRemembered() {
  email.value = rememberedEmail;
  clearErrors();
  focusField("password");
}
</script>

<template>
  <div
    class="flex min-h-screen flex-col"
    :style="{
      backgroundColor: brand.backgroundColor,
      color: brand.accentColor,
      fontFamily: brand.fontBody,
    }"
  >
    <main class="flex flex-1 items-center justify-center p-5">
      <div class="w-full max-w-[640px]">
        <!-- wordmark -->
        <div class="mb-5 flex items-end gap-2">
          <div class="flex h-5 items-end gap-1" aria-hidden="true">
            <span
              v-for="(s, i) in spines"
              :key="i"
              class="block rounded-[1px] motion-safe:transition-transform motion-safe:duration-200 motion-safe:ease-[cubic-bezier(0.4,0,0.2,1)]"
              :style="{
                width: s.w + 'px',
                height: s.h + 'px',
                backgroundColor: brand.primaryColor,
                opacity: s.o,
                transform: mounted ? 'scaleY(1)' : 'scaleY(0.2)',
                transformOrigin: 'bottom',
                transitionDelay: i * 20 + 'ms',
              }"
            />
          </div>
          <p class="text-[16px] font-semibold leading-none" :style="{ color: brand.primaryColor }">
            book2 vue django
          </p>
        </div>

        <section class="rounded-[12px] border p-5" :style="{ borderColor: hairline }">
          <!-- why you are here -->
          <Transition
            enter-from-class="opacity-0 -translate-y-1"
            enter-active-class="motion-safe:transition motion-safe:duration-200 motion-safe:ease-[cubic-bezier(0.4,0,0.2,1)]"
            leave-active-class="motion-safe:transition motion-safe:duration-100"
            leave-to-class="opacity-0"
          >
            <div
              v-if="showNotice && status !== 'success'"
              class="mb-5 flex items-start gap-2 rounded-[12px] px-2.5 py-2"
              :style="{ backgroundColor: tint }"
            >
              <IconAlertCircle class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
              <p class="text-[14px] leading-6">
                Your shelves are private, so they stay closed until you sign in. Last session on
                this browser ended {{ lastSeen }}.
              </p>
              <button
                type="button"
                class="-m-1 ml-auto flex h-11 w-11 shrink-0 items-center justify-center rounded-full transition-colors duration-150 hover:bg-black/5 focus-visible:ring-2 focus-visible:ring-offset-2"
                :style="ring"
                aria-label="Dismiss this notice"
                @click="showNotice = false"
              >
                <IconX class="h-4 w-4" aria-hidden="true" />
              </button>
            </div>
          </Transition>

          <!-- signed in / account created -->
          <Transition
            enter-from-class="opacity-0 translate-y-1"
            enter-active-class="motion-safe:transition motion-safe:duration-200 motion-safe:ease-[cubic-bezier(0.4,0,0.2,1)]"
          >
            <div v-if="status === 'success'" key="done">
              <div class="flex items-center gap-2">
                <IconCheckCircle
                  class="h-5 w-5"
                  aria-hidden="true"
                  :style="{ color: brand.primaryColor }"
                />
                <h1
                  class="text-[20px] font-semibold leading-tight"
                  :style="{ color: brand.primaryColor }"
                >
                  {{ doneMode === "signup" ? "Account created" : "Signed in" }}
                </h1>
              </div>
              <p class="mt-2 text-[16px] leading-6" :style="{ color: brand.neutralColor }">
                {{
                  doneMode === "signup"
                    ? "You are signed in as " +
                      doneAs +
                      ". Start by making a shelf, then put books on it."
                    : "Signed in as " +
                      doneAs +
                      ". Everything on your shelves is where you left it."
                }}
              </p>
              <Button
                class="mt-5 h-11 w-full rounded-[12px] text-[16px] font-medium transition-opacity duration-150 hover:opacity-90 focus-visible:ring-2 focus-visible:ring-offset-2"
                :style="{
                  backgroundColor: brand.primaryColor,
                  color: brand.backgroundColor,
                  ...ring,
                }"
                @click="navigate('shelves')"
              >
                {{ doneMode === "signup" ? "Make my first shelf" : "Open my shelves" }}
              </Button>
              <button
                type="button"
                class="mt-2 h-11 w-full rounded-[12px] text-[14px] underline underline-offset-4 transition-colors duration-150 hover:bg-black/5 focus-visible:ring-2 focus-visible:ring-offset-2"
                :style="{ color: brand.neutralColor, ...ring }"
                @click="startOver"
              >
                This is not me, use another account
              </button>
            </div>

            <div v-else key="form">
              <h1
                class="text-[20px] font-semibold leading-tight"
                :style="{ color: brand.primaryColor }"
              >
                {{ heading }}
              </h1>
              <p class="mt-1.5 text-[14px] leading-6" :style="{ color: brand.neutralColor }">
                {{ subhead }}
              </p>

              <div
                role="tablist"
                aria-label="Sign in or create an account"
                class="mt-5 inline-flex rounded-full border p-1"
                :style="{ borderColor: hairline }"
              >
                <button
                  v-for="t in modes"
                  :id="'tab-' + t.key"
                  :key="t.key"
                  role="tab"
                  type="button"
                  :aria-selected="mode === t.key"
                  :aria-controls="'panel-' + t.key"
                  :tabindex="mode === t.key ? 0 : -1"
                  class="h-11 rounded-full px-5 text-[14px] font-medium transition-colors duration-150 ease-[cubic-bezier(0.4,0,0.2,1)] focus-visible:ring-2 focus-visible:ring-offset-2"
                  :style="
                    mode === t.key
                      ? {
                          backgroundColor: brand.primaryColor,
                          color: brand.backgroundColor,
                          ...ring,
                        }
                      : { color: brand.neutralColor, ...ring }
                  "
                  @click="setMode(t.key)"
                  @keydown.left.prevent="onTabKey(-1)"
                  @keydown.right.prevent="onTabKey(1)"
                >
                  {{ t.label }}
                </button>
              </div>

              <form
                :id="'panel-' + mode"
                role="tabpanel"
                :aria-labelledby="'tab-' + mode"
                class="mt-5"
                novalidate
                @submit.prevent="submit"
              >
                <div>
                  <Label
                    for="email"
                    class="text-[14px] font-medium"
                    :style="{ color: brand.accentColor }"
                  >
                    Email
                  </Label>
                  <Input
                    id="email"
                    v-model="email"
                    type="email"
                    autocomplete="email"
                    inputmode="email"
                    :aria-invalid="errors.email ? 'true' : 'false'"
                    :aria-describedby="errors.email ? 'email-error' : undefined"
                    :class="fieldBase"
                    :style="{
                      borderColor: errors.email ? brand.primaryColor : hairline,
                      color: brand.accentColor,
                      ...ring,
                    }"
                    placeholder="you@yourdomain.com"
                  />
                  <p
                    v-if="errors.email"
                    id="email-error"
                    class="mt-1.5 flex items-start gap-1.5 text-[14px] leading-5"
                    :style="{ color: brand.primaryColor }"
                  >
                    <IconAlertCircle class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                    <span>{{ errors.email }}</span>
                  </p>
                  <button
                    v-if="takenEmail"
                    type="button"
                    class="mt-2 h-11 rounded-full border px-5 text-[14px] font-medium transition-colors duration-150 hover:bg-black/5 focus-visible:ring-2 focus-visible:ring-offset-2"
                    :style="{ borderColor: hairline, color: brand.primaryColor, ...ring }"
                    @click="setMode('signin')"
                  >
                    Sign in with {{ takenEmail }} instead
                  </button>
                  <button
                    v-else-if="mode === 'signin' && !email"
                    type="button"
                    class="mt-2 h-11 rounded-full border px-5 text-[12px] font-medium transition-colors duration-150 hover:bg-black/5 focus-visible:ring-2 focus-visible:ring-offset-2"
                    :style="{ borderColor: hairline, color: brand.neutralColor, ...ring }"
                    :aria-label="'Fill in the remembered email ' + rememberedEmail"
                    @click="useRemembered"
                  >
                    Last used here: {{ rememberedEmail }}
                  </button>
                </div>

                <div class="mt-5">
                  <Label
                    for="password"
                    class="text-[14px] font-medium"
                    :style="{ color: brand.accentColor }"
                  >
                    Password
                  </Label>
                  <p
                    v-if="mode === 'signup'"
                    id="password-help"
                    class="mt-1 text-[12px] leading-5"
                    :style="{ color: brand.neutralColor }"
                  >
                    At least 8 characters. Nothing is emailed to you, so pick one you will remember.
                  </p>
                  <Input
                    id="password"
                    v-model="password"
                    type="password"
                    :autocomplete="mode === 'signin' ? 'current-password' : 'new-password'"
                    :aria-invalid="errors.password ? 'true' : 'false'"
                    :aria-describedby="
                      errors.password
                        ? 'password-error'
                        : mode === 'signup'
                          ? 'password-help'
                          : undefined
                    "
                    :class="fieldBase"
                    :style="{
                      borderColor: errors.password ? brand.primaryColor : hairline,
                      color: brand.accentColor,
                      ...ring,
                    }"
                    placeholder="&lt;your-password&gt;"
                  />
                  <p
                    v-if="errors.password"
                    id="password-error"
                    class="mt-1.5 flex items-start gap-1.5 text-[14px] leading-5"
                    :style="{ color: brand.primaryColor }"
                  >
                    <IconAlertCircle class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                    <span>{{ errors.password }}</span>
                  </p>
                </div>

                <Transition
                  enter-from-class="opacity-0 -translate-y-1"
                  enter-active-class="motion-safe:transition motion-safe:duration-200 motion-safe:ease-[cubic-bezier(0.4,0,0.2,1)]"
                >
                  <div
                    v-if="errors.form"
                    role="alert"
                    class="mt-5 flex items-start gap-2 rounded-[12px] border px-2.5 py-2"
                    :style="{ borderColor: brand.primaryColor }"
                  >
                    <IconAlertCircle class="mt-0.5 h-4 w-4 shrink-0" aria-hidden="true" />
                    <p class="text-[14px] leading-5">
                      {{ errors.form }}
                      <span
                        v-if="attempts >= 2"
                        class="block"
                        :style="{ color: brand.neutralColor }"
                      >
                        Check for a stray space at the start of either field, then try once more.
                      </span>
                    </p>
                  </div>
                </Transition>

                <Button
                  type="submit"
                  :disabled="status === 'loading'"
                  class="mt-5 flex h-11 w-full items-center justify-center gap-2 rounded-[12px] text-[16px] font-medium transition-opacity duration-150 ease-[cubic-bezier(0.4,0,0.2,1)] hover:opacity-90 disabled:cursor-not-allowed disabled:opacity-60 focus-visible:ring-2 focus-visible:ring-offset-2"
                  :style="{
                    backgroundColor: brand.primaryColor,
                    color: brand.backgroundColor,
                    ...ring,
                  }"
                >
                  <span
                    v-if="status === 'loading'"
                    class="flex items-end gap-1 motion-safe:animate-pulse"
                    aria-hidden="true"
                  >
                    <span
                      class="block h-2 w-1 rounded-[1px]"
                      :style="{ backgroundColor: brand.backgroundColor }"
                    />
                    <span
                      class="block h-2.5 w-1 rounded-[1px]"
                      :style="{ backgroundColor: brand.backgroundColor }"
                    />
                    <span
                      class="block h-1.5 w-1 rounded-[1px]"
                      :style="{ backgroundColor: brand.backgroundColor }"
                    />
                  </span>
                  {{ submitLabel }}
                </Button>

                <p class="mt-5 text-[12px] leading-5" :style="{ color: brand.neutralColor }">
                  <template v-if="mode === 'signin'">
                    Forgotten your password? This version sends no email, so there is no reset link.
                    Ask whoever set up the server to make you a new account.
                  </template>
                  <template v-else>
                    Creating an account signs you straight in. No confirmation email, no card
                    details.
                  </template>
                </p>
              </form>
            </div>
          </Transition>
        </section>
      </div>
    </main>

    <footer class="border-t" :style="{ borderColor: hairline }">
      <div class="mx-auto flex max-w-[640px] flex-wrap items-center justify-between gap-2 p-5">
        <p class="text-[12px]" :style="{ color: brand.neutralColor }">
          book2 vue django, a personal bookshelf.
        </p>
        <p
          class="text-[12px]"
          style="font-variant-numeric: tabular-nums"
          :style="{ color: brand.neutralColor }"
        >
          Every shelf holds up to 50 books.
        </p>
      </div>
    </footer>
  </div>
</template>
