# BEGIN insa_asamasi
# Birinci asama: yalnizca Node/npm/derleme araclarini icerir, nihai imaja
# HIC girmez (cok asamali build, Unite 2).
FROM node:24-alpine AS insa
WORKDIR /uygulama
# END insa_asamasi

# BEGIN bagimlilik_kurulumu
# package.json/package-lock.json kaynak koddan ÖNCE kopyalanır: yalnızca
# bağımlılıklar değiştiğinde bu katman yeniden inşa edilir.
COPY package.json package-lock.json ./
RUN npm ci
# END bagimlilik_kurulumu

# BEGIN derleme_calistir
# `.env.production` (VITE_API_URL=/api) otomatik okunur; `npm run build`
# Hf.3'ten beri DEĞİŞMEYEN komuttur.
COPY . .
RUN npm run build
# END derleme_calistir

# BEGIN servis_asamasi
# Ikinci asama: yalnizca statik dosyalari ve nginx'i icerir; Node, npm,
# node_modules/, kaynak .tsx dosyalari nihai imajin DISINDA kalir.
FROM nginx:1.30-alpine AS servis
# END servis_asamasi

# BEGIN statik_dosyalari_kopyala
COPY --from=insa /uygulama/dist /usr/share/nginx/html
# END statik_dosyalari_kopyala

# BEGIN nginx_yapilandirmasi_kopyala
COPY nginx.conf /etc/nginx/conf.d/default.conf
EXPOSE 80 443
# END nginx_yapilandirmasi_kopyala
