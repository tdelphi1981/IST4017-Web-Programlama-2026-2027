import { fileURLToPath } from 'node:url';

// BEGIN vite_react_eklentisi
import react from '@vitejs/plugin-react';
import { defineConfig } from 'vite';

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  // END vite_react_eklentisi
  // BEGIN vite_alias_yapilandirmasi
  // Hf.15, Ünite 2: `@` -> `src/` - özellik-tabanlı bir klasörlemede derin
  // göreli yollar (`../../../ortak/api/istemci.ts`) yerine `@/ortak/api/
  // istemci.ts` gibi bir yol yazılır; bu, `tsconfig.app.json`'daki `paths`
  // GİRDİSİYLE (aşağıya bakınız) BİRLİKTE çalışmalıdır - biri EKSİK
  // kalırsa derleme YİNE çalışır ama tip denetimi/otomatik tamamlama
  // ÇALIŞMAZ. `fileURLToPath(new URL(...))`, `import.meta.url`'den mutlak
  // bir dosya yolu üretir - bu proje `"type": "module"` olduğu için
  // `__dirname` doğrudan KULLANILAMAZ.
  resolve: {
    alias: {
      '@': fileURLToPath(new URL('./src', import.meta.url)),
    },
  },
  // END vite_alias_yapilandirmasi
});
