import { defineConfig } from 'astro/config';

export default defineConfig({
  site: 'https://andiekobbietks.github.io/AgentSON',
  base: '/AgentSON',
  outDir: './dist',
  build: {
    format: 'directory',
  },
});
