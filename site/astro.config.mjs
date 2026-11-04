// @ts-check
import { defineConfig } from "astro/config";

export default defineConfig({
  site: "https://www.windtech.es",
  trailingSlash: "always",
  build: { format: "directory" },
  redirects: { "/": "/en/" },
  devToolbar: { enabled: false },
});
