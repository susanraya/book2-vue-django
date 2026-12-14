import js from "@eslint/js";
import pluginVue from "eslint-plugin-vue";
import globals from "globals";
import tseslint from "typescript-eslint";
import prettier from "eslint-config-prettier";

export default tseslint.config(
  { ignores: ["dist", "coverage"] },
  {
    extends: [
      js.configs.recommended,
      ...tseslint.configs.recommended,
      ...pluginVue.configs["flat/recommended"],
      prettier,
    ],
    files: ["**/*.{ts,vue}"],
    languageOptions: {
      ecmaVersion: 2022,
      globals: globals.browser,
      // `<script lang="ts">` blocks are TypeScript.
      parserOptions: { parser: tseslint.parser },
    },
    rules: {
      // Screens are named after their routes ("Login", "Orders"), one word by design.
      "vue/multi-word-component-names": "off",
    },
  },
  {
    // The kit is one module of small components, named as the React kit names them
    // (Button, Select, Table), which screens use as <Button>, never as the HTML element.
    files: ["src/lib/**"],
    rules: {
      "vue/one-component-per-file": "off",
      "vue/no-reserved-component-names": "off",
    },
  },
  {
    // The generated schema is the generator's output, not code to lint.
    ignores: ["src/api/schema.ts"],
  },
  {
    // The API is called only through the generated client (src/api/), so a field renamed
    // on the server fails the type check, not a screen. Tests may stub fetch.
    files: ["src/**/*.{ts,vue}"],
    ignores: ["src/api/**", "src/**/*.test.ts", "src/test-setup.ts"],
    rules: {
      "no-restricted-globals": [
        "error",
        {
          name: "fetch",
          message:
            "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
        },
      ],
      "no-restricted-properties": [
        "error",
        {
          object: "window",
          property: "fetch",
          message:
            "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
        },
        {
          object: "globalThis",
          property: "fetch",
          message:
            "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
        },
      ],
      "no-restricted-imports": [
        "error",
        {
          paths: [
            {
              name: "axios",
              message:
                "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
            },
            {
              name: "openapi-fetch",
              message:
                "Call the API only through the generated client in src/api/client.ts (run `npm run gen:api` after a backend change).",
            },
          ],
        },
      ],
    },
  },
);
