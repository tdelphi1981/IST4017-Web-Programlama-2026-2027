import { BrowserRouter, Route, Routes } from 'react-router';
import { OturumProvider, KorumaliRota } from '@/ozellikler/oturum';
import { HataSiniri } from '@/ortak/bilesenler/HataSiniri.tsx';
import { Duzen } from '@/ortak/Duzen.tsx';
import { EtkinliklerSayfasi } from '@/sayfalar/EtkinliklerSayfasi.tsx';
import { EtkinlikDetaySayfasi } from '@/sayfalar/EtkinlikDetaySayfasi.tsx';
import { BiletlerimSayfasi } from '@/sayfalar/BiletlerimSayfasi.tsx';
import { GirisSayfasi } from '@/sayfalar/GirisSayfasi.tsx';
import { KayitSayfasi } from '@/sayfalar/KayitSayfasi.tsx';
import { YoneticiPaneli } from '@/sayfalar/YoneticiPaneli.tsx';
import { BulunamadiSayfasi } from '@/sayfalar/BulunamadiSayfasi.tsx';

// BEGIN app_router
// Uygulamanın TAMAMI artık HEM BrowserRouter HEM OturumProvider İÇİNDE
// yaşar (OturumProvider dıştadır - useOturum() her rotada kullanılabilir
// olmalıdır, ör. Duzen'in nav çubuğu). Hf.15: rota ağacının TAMAMI ARTIK
// bir `HataSiniri` (error boundary) İLE sarılır - bir bileşen İÇİNDE
// beklenmeyen bir render hatası fırlarsa TÜM uygulama BEYAZ ekran vermez,
// yalnızca bir yedek arayüz gösterilir (bkz. ders notu Ünite 3).
// "giris"/"kayit" herkese AÇIK rotalardır; "biletlerim" KorumaliRota
// İÇİNE, "yonetici" ise KorumaliRota rolGerekli="yonetici" İÇİNE alınır -
// giriş YAPMAMIŞ bir kullanıcı /biletlerim'e giderse ANINDA /giris'e
// yönlendirilir; giriş yapmış bir müşteri /yonetici'ye giderse bir
// "yetkiniz yok" mesajı görür.
export function App() {
  return (
    <HataSiniri>
      <BrowserRouter>
        <OturumProvider>
          <Routes>
            <Route element={<Duzen />}>
              <Route index element={<EtkinliklerSayfasi />} />
              <Route path="etkinlikler/:id" element={<EtkinlikDetaySayfasi />} />
              <Route path="giris" element={<GirisSayfasi />} />
              <Route path="kayit" element={<KayitSayfasi />} />
              <Route
                path="biletlerim"
                element={
                  <KorumaliRota>
                    <BiletlerimSayfasi />
                  </KorumaliRota>
                }
              />
              <Route
                path="yonetici"
                element={
                  <KorumaliRota rolGerekli="yonetici">
                    <YoneticiPaneli />
                  </KorumaliRota>
                }
              />
              <Route path="*" element={<BulunamadiSayfasi />} />
            </Route>
          </Routes>
        </OturumProvider>
      </BrowserRouter>
    </HataSiniri>
  );
}
// END app_router
