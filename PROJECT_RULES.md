# 📜 Project Rules & Standards: Professional Uzbek AI Video Dubbing

> **MANDATORY RULES FOR ALL AGENTS AND DEVELOPERS IN THIS REPOSITORY.**
> Ushbu qoidalar foydalanuvchining qat'iy talablari asosida shakllantirilgan bo'lib, kelajakdagi barcha topshiriqlarda to'liq va istisnosiz amal qilinishi shart.

---

## 🚫 1. Strict Prohibition of `edge-tts` (Umuman Taqiqlangan)
* **Qoida:** Loyihada `edge-tts` (Microsoft Edge TTS / Azure online cloud TTS) dan foydalanish **qat'iyan taqiqlanadi**.
* **Sababi:** Foydalanuvchi talabi bo'yicha loyihadan to'liq chiqarib tashlangan; sun'iy/robot ovozdan saqlanish va to'liq mahalliy (offline) xavfsiz neyrotarmoq modeliga tayanish talab etiladi.
* **Yechim:** Dublyaj va ovoz sintezi uchun faqat mahalliy **Navoiy-TTS (CosyVoice2 0.5B + 600h studio `emotion_600h_joint.pt`)** neyrotarmoq modeli va tabiiy inson ovozi profillaridan (`nurli_media`, `donolik_sari`, `najot_nur`) foydalaniladi.

---

## 🗣️ 2. Authentic Native Uzbek Spoken Speech (Sof va Tabiiy O'zbekcha Nutq)
* **Qoida:** Har bir so'z xalqimiz real hayotda qanday gapirsa, shunday jonli, tabiiy va sof o'zbekcha talaffuz qilinishi shart. Ruscha, inglizcha yoki sun'iy mexanik buzilishlarga yo'l qo'yilmaydi.
* **Maxsus atamalarning fonetik qoidalari:**
  * **«al-Xorazmiy»**: Defislarsiz, ravon fonetik bo'laklar bilan yoziladi.
  * **«Xorazm»**: Model affikslar (`-dan`) qo'shilganda tovushni yutib yoki slurlab (`haramden` deb) yubormasligi uchun sintaktik ravon iboralar bilan (masalan: *«Xorazm diyoridan»*) beriladi.
  * **«algebra»**: Qwen2 tokenizatori inglizcha /dʒ/ («aljebra») yoki arabcha buzilish bermasligi uchun qat'iy fonetik subword ajratish (`al geb ra`) bilan kiritiladi, bu esa asl jarangdor qattiq /ɡ/ portlovchi tovushini ta'minlaydi.
  * **«algoritm»**: O'zbek tili talaffuz me'yorlariga moslab, toza va jarangdor talaffuz etiladi.
* **Neyrosintez konfiguratsiyasi:**
  * Tokenlarni sun'iy jazolash (haddan tashqari yuqori repetition penalty) taqiqlanadi — aks holda model boshqa tillarga (ibroniy, urdu, xitoy, inglizcha so'zlar) chalg'ib ketadi.
  * Har bir segment uchun ko'p urug'li (multi-seed search) saralash qo'llaniladi: `seeds = [1986, 2024, 42, 100, 777, 314, 555]`.

---

## ⏱️ 3. Visual Scene Synchronization (Kadrlarga 100% Sinxronizatsiya)
* **Qoida:** Har bir so'z ekrandagi tasvirga original videodagidek aniq mos kelishi shart. Ovoz kechikib, tasvir oldinlab ketishiga (Lag/Cumulative Drift) aslo yo'l qo'yilmaydi.
* **Ovozni tezlashtirmaslik sharti:** *«Ovoz tezlashib ketishi kerak emas, tabiiy va original video kabi chiqsin.»*
* **Professional yechim metodologiyasi (ADR / Dubbing Standards):**
  1. **Dramaturgik matn adaptatsiyasi:** Inglizcha qisqa jumlalarni so'zma-so'z ko'p bo'g'inli qilib tarjima qilmasdan, asl ma'noni to'liq saqlagan holda ixcham, adabiy va ayni shu kadr davomiyligiga tabiiy ravishda sig'adigan qilib o'zbekchalashtirish.
  2. **Vizual kadrlarga qat'iy bog'lash (Frame Anchor Lock):** Segment boshlanishi videodagi tegishli sahna boshlanadigan soniyaga (`seg.start`) qulflanadi. Bitta gapning cho'zilishi keyingi barcha gaplarni zanjirli ravishda surib ketmasligi shart.
  3. **Vokal buferi va bo'shliqlarni tozalash:** Har bir audio boshidagi va oxiridagi keraksiz jimliklar (`trim_silence`) tozalanadi. Har bir jumla kadr almashuvidan 0.3 – 0.8 soniya oldin tabiiy nafas va intonatsiya bilan yakunlanishi lozim.

---

## 🚫 4. Subtitles Policy (Subtitrsizlik Qoidasi)
* **Qoida:** Foydalanuvchi alohida va aniq talab qilmagan taqdirda, videoga **subtitr qo'yilmaydi** (zero burned-in subtitles).
* **Natija:** Video faqat toza original tasvir va unga mukammal montaj qilingan o'zbekcha ovoz yo'lakchasidan (dublyaj) iborat bo'ladi.

---

## 📁 5. Single Output Guarantee (Yagona Chiqish Fayli Kafolati)
* **Qoida:** `data/output/` papkasida faqat va faqat **bitta yakuniy master video fayli** bo'lishi shart:
  ```text
  data/output/video_uzbek_full.mp4
  ```
* Barcha oraliq, test, qismlarga bo'lingan yoki render qilingan eski fayllar avtomatik ravishda o'chirilishi va tozalanib turilishi shart.

---

## 🔍 6. Automated Whisper Quality Control Loop (Sifat Nazorati)
* **Qoida:** Ovoz sintez qilingandan keyin, uni montajga qo'shishdan oldin **Whisper neyrotarmog'i orqali avtomatik audit qilinishi shart**.
* **Mezonlar:**
  * Whisper matnida faqat toza o'zbekcha fonetika bo'lishi kerak.
  * Chet tillari (inglizcha so'zlar, xitoy, arab, urdu, ibroniy yozuvlari) umuman uchramasligi shart.
  * Agar biron segmentda xatolik aniqlansa, u avtomatik ravishda boshqa urug' (seed) yoki moslashtirilgan matn bilan qayta sintezlanadi.

---

## 🎚️ 7. Broadcast Audio Mastering Standards
* **Vokal va musiqa balansi:**
  * Meta Demucs `htdemucs` yordamida original nutq 100% tozalangan instrumental fon saqlanadi.
  * Vokal trek xalqaro EBU R128 (-14 LUFS) eshittirish standartida masterlanadi.
  * Chastota sozlamalari: 75 Hz yuqori chastotali filtr, 220 Hz iliq ko'krak rezonansi, 3400 Hz jarangdorlik va 10500 Hz kristall tiniqlik.
