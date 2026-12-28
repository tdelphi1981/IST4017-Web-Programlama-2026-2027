import { Component, type ErrorInfo, type ReactNode } from 'react';

interface HataSiniriProps {
  children: ReactNode;
}

interface HataSiniriState {
  hataVarMi: boolean;
}

// BEGIN hata_siniri_bilesen
// React'in error boundary (hata sınırı) API'si - `static
// getDerivedStateFromError`/`componentDidCatch` - YALNIZCA sınıf
// bileşenlerinde MEVCUTTUR; bu yazının yazıldığı tarihte (React 19) bunun
// için bir HOOK EŞDEĞERİ YOKTUR. Bu proje boyunca "her bileşen bir
// FONKSİYONDUR" disiplininin TEK, teknik olarak ZORUNLU istisnasıdır -
// bir üslup tercihi DEĞİL, React'in kendi kısıtıdır.
//
// HataSiniri yalnız BEKLENMEYEN RENDER hatalarını (bir bileşen içinde
// fırlatılan bir JS istisnasını) yakalar; bir `apiGet` çağrısından dönen
// `ApiHatasi` bununla KARIŞTIRILMAZ - o zaten sayfa içi `HataMesaji` ile
// ele alınır, hata sınırına hiç ULAŞMAZ (bkz. ders notu Ünite 3).
// BEGIN hata_siniri_bilesen_yasam_dongusu
export class HataSiniri extends Component<HataSiniriProps, HataSiniriState> {
  state: HataSiniriState = { hataVarMi: false };

  static getDerivedStateFromError(): HataSiniriState {
    // Bir SONRAKİ render'da yedek arayüzün gösterilmesi için state günceller.
    return { hataVarMi: true };
  }

  componentDidCatch(hata: Error, bilgi: ErrorInfo): void {
    // Gerçek hata burada bir günlükleme servisine (Sentry vb.) gönderilebilir;
    // bu ders yalnızca konsola yazar (ipucu: ders notu Ünite 3).
    console.error('Beklenmeyen bir render hatası yakalandı:', hata, bilgi);
  }
// END hata_siniri_bilesen_yasam_dongusu

  // BEGIN hata_siniri_bilesen_render
  render(): ReactNode {
    if (this.state.hataVarMi) {
      return (
        <div className="hata-siniri">
          <h2>Bir şeyler ters gitti</h2>
          <p>Sayfa render edilirken beklenmeyen bir hata oluştu.</p>
        </div>
      );
    }
    return this.props.children;
  }
}
  // END hata_siniri_bilesen_render
// END hata_siniri_bilesen
