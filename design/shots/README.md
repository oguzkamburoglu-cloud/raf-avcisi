# Mağaza ekran görüntüleri (6 ekran × 7 dil × iOS/Android)

1. `python3 prep.py <index-vNN.html> /tmp/shots/game.html` (yayındaki sürümün web dosyası; __g kancası ekler)
2. Bu klasördeki dosyaları /tmp/shots'a kopyala, orada `python3 -m http.server 8811 &`
3. `node raw.cjs <dil> <ios|android>` → raw/<dil>/<cihaz>/{play,belt,cook,market,map,menu}.png
4. `node compose.cjs <dil> <ios|android>` → out/<dil>/<cihaz>/1-play.png … 6-menu.png (yazılar caps.json)
5. out/ → store/screenshots/, sonra yükle: App Store `ios-urunler` what=ekran (açık yeni sürüme), Play `scripts/store-shots.py play` (PLAY_KEY).

Kural: yazılarda indirim/ücretsiz/% yok (Apple 2.3.7). Görüntüler yayındaki sürümde olan ekranları göstermeli.
12 Ara 2026 seti index-v40.html (1.7, main cf20f70) ile çekildi.
