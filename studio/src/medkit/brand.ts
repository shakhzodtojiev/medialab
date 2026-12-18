/**
 * Clinic contact data for the end card of every film.
 * Source: the owner's own video description text (2026-12-07). Edit only with the owner's words.
 */
export const CLINIC = {
  /** Owner's spelling everywhere: one font, all caps (2026-12-07). */
  name: "ЯНГИ ЗАМОН УРОЛОГИЯ ТИББИЁТ МАРКАЗИ",
  call: "Қўнғироқ қилинг ва",
  callAccent: "консультацияга ёзилинг",
  phone: "+998 99 504-03-03",
  phoneTel: "+998995040303",
  site: "yangizamon.uz",
  siteUrl: "https://yangizamon.uz",
  address: ["Навоий вилояти, Кармана тумани,", "Ислом Каримов проспекти, Бештут кўчаси, 7А"],
  qrCaption: "Сайтга ўтиш",
  wish: "Кунингиз хайрли ўтсин!",
};

/** The same card in Latin, for films of the Yangi Zamon urologiya channel (Latin only); words from CLINIC_DESCRIPTION. */
export const CLINIC_LATIN: Clinic = {
  ...CLINIC,
  name: "YANGI ZAMON UROLOGIYA TIBBIYOT MARKAZI",
  call: "Qo‘ng‘iroq qiling va",
  callAccent: "konsultatsiyaga yoziling",
  address: ["Navoiy viloyati, Karmana tumani,", "Islom Karimov prospekt, Beshtut ko‘chasi, 7A"],
  qrCaption: "Saytga o‘tish",
  wish: "Kuningiz xayrli o‘tsin!",
};

/** Same text, Latin, for the YouTube description / pinned comment (written under every video). */
export const CLINIC_DESCRIPTION = `Qo'ng'iroq qiling va konsultatsiyaga yoziling.
📱 +99899 504 03 03
🌐 Veb sahifamiz: https://yangizamon.uz
📍Manzil: Navoiy viloyati, Karmana tumani, Islom Karimov prospekt, Beshtut ko'chasi, 7A
🌞 Kuningiz xayrli o'tsin!`;

export type Clinic = typeof CLINIC;
