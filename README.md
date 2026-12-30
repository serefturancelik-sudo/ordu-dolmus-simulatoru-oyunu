# ordu-dolmus-simulatoru-oyunu

Ordu'nun Altınordu ilçesinin gerçek sokak haritasında geçen, tarayıcıda çalışan 3B dolmuş ve otobüs simülatörü. Yapım aşamasında.

## Çalıştırma

    node test/sunucu.mjs

Sonra tarayıcıda http://localhost:8123 adresini aç. WebGL2 gerekir. Derleme adımı yok.

## Klasörler

- `index.html`, `js/`: oyun
- `data/`: oyunun kullandığı hazır harita, doku ve araç paketleri
- `lib/`: Three.js 0.170.0
- `araclar/harita/`: harita verisini hazırlayan Python betikleri. Ham indirmeler (`araclar/data/`) depoda yok.
- `araclar/arac/`: araç modelleri ve kabin ışığı. Örnek: `node araclar/arac/uret.mjs dolmus`
- `test/`: Playwright ve Node testleri
- `notlar/`: hat araştırması

## Veri kaynakları

© OpenStreetMap katkıcıları, Overture Maps, Microsoft Building Footprints, Copernicus/ESA
