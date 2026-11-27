![Simülasyon Ekran Görüntüsü](assets/maze.png)
PyTorch, TensorFlow gibi hazır makine öğrenmesi kütüphanelerine hiç bulaşmadan; tamamen sıfırdan numPy ve pygameCe kullanarak geliştirdiğimiz evrimsel otonom labirent simülasyonu.

basitçe amacımız: Ajanlara labirenti ezberletmek değil, sadece göz (lidar sensörü) ve beyin (yapay sinir ağı) verip doğal seçilimle kendi yollarını bulmalarını sağlamak.

---

#sistemi nasıl kurduk?

projeyi anlaşılabilir kılmak adına 4 temiz modüle böldüm:

maze.py ortam : 10x10 labirentimizi oluşturduk. Ajanlar hedefe dümdüz koşup kolayca bitiremesin diye araya bilerek sahte çıkışlar (çıkmaz sokaklar) koyduk. Ajanın önünden 5 farklı açıyla  görünmez lidar ışınları gönderip duvar mesafesini ölçmesini sağladık.

agent.py (beyin ve fizik) : Her ajanın kafasına `6 -> 6 -> 2` boyutunda küçük bir yapay sinir ağı yerleştirdik. Sensörlerden gelen 6 veriyi alıp dönüş ve hız kararına çeviriyor. Olduğu yerde sabit kalıp yaşam süresini arttırıp tembellik yaratanlar için ise  (`idle_steps`) ekledik.

evolution.py (doğal seçilim):  Her neslin sonunda en başarılı %20'lik seçilmiş kesimi hayatta tuttuk, geri kalan başarısız %80'i eledik. Hayatta kalanları kendi aralarında çaprazlayıp (crossover) üzerine mutasyon (`%15` normal, `%2` sıçrama) ekleyerek yeni nesiller ürettik.

main.py (simülasyon): Başta 'matplotlib' denedim ama kastığı ve haritayı kaydırdığı için 'Pygame-CE'ye' geçtim. 60 FPS akıcı şekilde ajanların hareketini ve lider ajanın lidar ışınlarını canlı izleyebildiğimiz bir simulasyon ortamı yarattım.

---

Ödül (Fitness) Mantığımız

Ajanlar sahte çıkışlara girip hedefe kuş uçuşu yaklaştıklarını sanmasınlar diye ödül sistemini dengeledim:

Fitness = (10 / (d_hedef + 1)) + (0.5 * N_kesif) + B_hedef

* Hedefe yaklaştıkça puan artıyor.
* Gezdikleri her yeni kare için ekstra keşif puanı ($0.5$) alıyorlar çünkü çıkmaz sokaklardan çıkıp yeni yollar keşfeden türler istiyoruz
* Çıkışa ulaşanlara +50 puan ve en az adımla bitirene ekstra hız bonusu veriyoruz

---

Simülasyon Sonuçları : (70 küsur nesil test ettik)
### Terminal Çıktı Kayıtları
![Gen 1-37 Çıktısı](assets/test1.png)
![Gen 36-72 Çıktısı](assets/test12.png)

50 ajanlı popülasyon ve nesil başına 150 adım sınırıyla çalıştırdığımız testlerde adım adım evrim:

| Nesil (Gen) | En İyi Fitness | Hedefe Ulaşan | Sahada Neler Oldu? |
| :--- | :---: | :---: | :--- |
| Gen 1 – 10 | 4.18 → 5.07 | 0 / 50 (%0) | Körlemesine rastgele hareket dönemi. Çoğu daha ilk duvarlara çarpıp ya da tembellikten elendi. |
| Gen 11 | 67.73 | 1 / 50 (%2) | Kırılma anı: İlk defa bir ajan sahte çıkışları atlatıp hedefe ulaştı ve puan 5.07'den 67.73'e fırladı. |
| Gen 14 – 16 | 68.91 | 12 / 50 (%24) | Elitizm ve çaprazlama (crossover) sayesinde başarılı genler popülasyona hızla yayıldı. |
| Gen 17 | 69.73 | 16 / 50 (%32) | Ajanlar rotayı neredeyse kusursuz optimize etti, çıkış süresi kısaldı. |
| Gen 37 – 38 | 69.81 | 25 / 50 (%50) | Ufak bir mutasyon daha kısa bir dönüş açısı yakaladı; popülasyonun yarısı hedefi buldu. |
| Gen 58 & 67 | 69.81 | 29 / 50 (%58) | Sürü bilinci oturdu, neslin yaklaşık %60'ı tek seferde çıkışı bulmaya başladı. |
| Gen 76 | 69.81 | 31 / 50 (%62) | Zirve performans: 50 ajandan 31'i labirenti başarıyla tamamladı. |

Çıktılardan Çıkardığımız Özet
1. Evrimsel Sıçrama (Gen 11): İlk 10 nesil boyunca kimse çıkışı bulamazken, 11. nesilde denk gelen doğru mutasyon kombinasyonu tüm popülasyonun kaderini değiştirdi.
2. Neden %100 Olmuyor?: 17. nesilden sonra en iyi rota (69.81) bulunmuş olmasına rağmen başarı oranının %38–%62 bandında gezmesinin sebebi bilerek koyduğumuz %2'lik ağır mutasyon oranı. Doğadaki gibi her nesilde bazı bireyler "kör" veya bozuk mutasyonlarla doğup eleniyor, bu da sistemin tek bir kalıba sıkışıp kalmasını önlüyor.

![Simülasyon Ekran Görüntüsü](assets/simulation.png)

---

Nasıl Çalıştırılır?

```bash
# Gerekli kütüphaneleri kur
pip install numpy pygame-ce

# Simülasyonu başlat (eğitimi hızlandırmak için F tuşuna basabilirsiniz)
python main.py