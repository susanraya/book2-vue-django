import { flushPromises, mount } from "@vue/test-utils";
import { createMemoryHistory, createRouter } from "vue-router";
import { describe, expect, it } from "vitest";

import ShelfDetail from "./ShelfDetail.vue";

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
