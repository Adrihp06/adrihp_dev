import { defineConfig } from 'astro/config';
import tailwind from '@astrojs/tailwind';
import sitemap from '@astrojs/sitemap';

// https://astro.build/config
export default defineConfig({
  site: 'https://adrihp.dev',
  output: 'static',
  // The sitemap lists every built page except the 404 page and the content-editor admin.
  integrations: [tailwind(), sitemap({ filter: page => !/\/(404|admin)(\/|$)/.test(new URL(page).pathname) })],
  build: {
    inlineStylesheets: 'auto',
  },
});
