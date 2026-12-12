/**
 * One worked example per template (prostate / urology topic). Replace text, numbers and art for a new video.
 * Numbers carry `src`; check every claim again before publishing.
 */
import type { ViralSpec } from "./types";

const BRAND = "ЯНГИ ЗАМОН · НАВОИЙ";
const CTA = { type: "cta" as const, text: "Кечиктирманг — *қўнғироқ қилинг*" };

export const SAMPLES: Record<string, ViralSpec> = {
  savol: {
    template: "savol", title: "Кечаси неча марта турасиз?", brand: BRAND,
    cover: { lines: ["КЕЧАСИ", "НЕЧА МАРТА", "ТУРАСИЗ?"], mark: "?", art: { kind: "patient", p: { time: "03:00" }, zoom: 1.9 }, badge: "03:00" },
    beats: [
      { type: "hook", sub: "Бир савол", text: "Кечаси ҳожатга *неча марта* турасиз?", art: { kind: "patient", p: { time: "03:00" }, zoom: 1.9 } },
      { type: "point", icon: "wc", text: "*Икки* ва ундан кўп марта бўлса", sub: "бу эътибор берадиган белги" },
      { type: "art", text: "Сабаби кўпинча — *простата*", art: { kind: "squeeze" } },
      { type: "point", icon: "ok", text: "Буни *даволаса* бўлади", sub: "Текширувдан бошланг" },
      CTA,
    ],
  },
  top3: {
    template: "top3", title: "Простата катталашишининг 3 белгиси", brand: BRAND,
    cover: { lines: ["ПРОСТАТАНИНГ", "3 БЕЛГИСИ"], mark: "3", kicker: "Топ-3", art: { kind: "dribble", zoom: 1.3 } },
    beats: [
      { type: "hook", sub: "Топ-3", text: "Простата катталашганини *қандай* билиш мумкин?" },
      { type: "point", n: 3, icon: "flow", text: "Оқим *сустлашади*", sub: "узилиб-узилиб келади" },
      { type: "point", n: 2, icon: "bed", text: "Кечаси *уйғониб* турасиз", sub: "уйқу бўлиниб кетади" },
      { type: "point", n: 1, icon: "wc", text: "Тез-тез ва *шошилинч* ҳожат", sub: "кундузи ҳам, кечаси ҳам" },
      { ...CTA, text: "Белги бўлса — *урологга* учранг" },
    ],
  },
  afsona: {
    template: "afsona", title: "Простата ҳақида 3 афсона", brand: BRAND,
    cover: { lines: ["ПРОСТАТА", "ҲАҚИДА", "3 АФСОНА"], mark: "АФСОНА?", art: { kind: "doctor", zoom: 1.4 } },
    beats: [
      { type: "hook", sub: "Афсона ва ҳақиқат", text: "Простата ҳақида *3 та афсона*" },
      { type: "myth", text: "Простата аденомаси — бу *саратон*" },
      { type: "fact", text: "Аденома — *хавфли бўлмаган* катталашиш", sub: "Лекин текширувдан ўтиш барибир керак" },
      { type: "myth", text: "Бу ёшга боғлиқ, *даволаб бўлмайди*" },
      { type: "fact", text: "Дори ва *замонавий операциялар* билан даволанади" },
      { type: "myth", text: "Шифокорга айтиш *уят*" },
      { type: "fact", text: "Бу *кенг тарқалган* ҳолат — уялиш шарт эмас" },
      CTA,
    ],
  },
  raqam: {
    template: "raqam", title: "Ҳар иккинчи эркакда", brand: BRAND,
    cover: { lines: ["ҲАР ИККИНЧИ", "ЭРКАКДА"], kicker: "51–60 ёшда", mark: "50%" },
    beats: [
      { type: "hook", text: "Бу *рақам* сизни ҳайрон қолдиради" },
      { type: "stat", value: 50, suffix: "%", text: "51–60 ёшдаги эркакларнинг *ярмида* простата катталашган", grid: { total: 100, mark: 50 },
        src: "Berry SJ et al. J Urol 1984;132(3):474-9 (autopsy prevalence of BPH)" },
      { type: "stat", value: 80, suffix: "%", text: "80 ёшдан кейин — *80 фоиздан* кўпида", grid: { total: 100, mark: 80 },
        src: "Berry SJ et al. J Urol 1984;132(3):474-9" },
      { type: "point", icon: "shield", text: "Демак, бу — *оддий ҳолат*", sub: "Уялиш эмас — текшириш керак" },
      CTA,
    ],
  },
  oldinKeyin: {
    template: "oldinKeyin", title: "Даволанмаса ва даволангандан кейин", brand: BRAND,
    cover: { lines: ["ОЛДИН", "ВА КЕЙИН"], mark: "➜", art: { kind: "patient", p: { mood: "calm" }, zoom: 1.9 } },
    beats: [
      { type: "hook", text: "Даволаниш ҳаётни *қандай* ўзгартиради?" },
      { type: "split",
        left: { label: "Даволанмаса", items: ["Кечаси тез-тез уйғониш", "Намозда хавотир", "Йўлда ҳожатхона излаш"], art: { kind: "patient", p: { time: "03:00" }, zoom: 1.9 }, tone: "bad" },
        right: { label: "Даволангандан кейин", items: ["Тинч уйқу", "Хотиржам намоз", "Эркин сафар"], art: { kind: "patient", p: { mood: "calm" }, zoom: 1.9 }, tone: "good" } },
      { type: "art", text: "Замонавий лазер усулида *терида кесик йўқ*", art: { kind: "endoscope", p: { stage: "laser" } } },
      { type: "point", icon: "doctor", text: "Натижа ҳар кимда *ҳар хил*", sub: "Урологингиз билан гаплашинг" },
      CTA,
    ],
  },
  chat: {
    template: "chat", title: "Урологга энг кўп бериладиган савол", brand: BRAND,
    cover: { lines: ["УРОЛОГГА", "САВОЛ"], mark: "...", art: { kind: "askDoctor", p: { q: "Бу нормалми?", a: "Текширамиз" }, zoom: 1.5 } },
    beats: [
      { type: "hook", sub: "Уролог жавоб беради", text: "Беморлар *энг кўп* сўрайдиган савол" },
      { type: "chat", messages: [
        { who: "q", text: "Кечаси 3 марта туриб кетаман. Бу *нормалми*?" },
        { who: "a", text: "Бу простата катталашишининг белгиси бўлиши мумкин." },
        { who: "a", text: "Текширувдан ўтинг — *сабабини* аниқ биласиз." },
      ] },
      { type: "chat", messages: [
        { who: "q", text: "Операция *қўрқинчлими*?" },
        { who: "a", text: "Замонавий лазер усулида *терида кесик бўлмайди*." },
        { who: "a", text: "Қайси усул мос — текширувдан кейин айтилади." },
      ] },
      CTA,
    ],
  },
  kun: {
    template: "kun", title: "Простата катталашган эркакнинг бир куни", brand: BRAND,
    cover: { lines: ["БИР КУН", "ПРОСТАТА", "БИЛАН"], mark: "03:00", art: { kind: "nightWake", zoom: 1.25 } },
    beats: [
      { type: "hook", text: "Простата катталашган эркакнинг *бир куни*" },
      { type: "time", time: "07:00", text: "Тонгда — *суст* ва узилиб келадиган оқим", art: { kind: "dribble" } },
      { type: "time", time: "13:00", text: "Пешинда — *таҳоратни* сақлаш қийин", art: { kind: "tahorat" } },
      { type: "time", time: "19:00", text: "Тўйда — *ўрнидан* тез-тез туриш", art: { kind: "gathering" } },
      { type: "time", time: "03:00", night: true, text: "Кечаси — яна *уйғониш*", art: { kind: "nightWake" } },
      { type: "point", icon: "ok", text: "Бу кунни *ўзгартирса* бўлади", sub: "Текширувдан бошланг" },
      CTA,
    ],
  },
  xato: {
    template: "xato", title: "Простата бўйича 3 та катта хато", brand: BRAND,
    cover: { lines: ["3 ТА", "КАТТА ХАТО"], mark: "✕", art: { kind: "patient", p: { time: "03:00" }, zoom: 1.9 } },
    beats: [
      { type: "hook", text: "Простата бўйича *3 та катта* хато" },
      { type: "point", n: 1, text: "Уялиб *индамай* юриш", sub: "Бу кенг тарқалган ҳолат" },
      { type: "point", n: 2, text: "Ўзбошимча *дори* ичиш", sub: "Дорини шифокор танлайди" },
      { type: "point", n: 3, text: "Даволанишни *кечиктириш*", sub: "Белгилар вақт ўтиб кучайиши мумкин" },
      CTA,
    ],
  },
  versus: {
    template: "versus", title: "Очиқ операция ёки лазер", brand: BRAND,
    cover: { lines: ["ОЧИҚ", "ЁКИ ЛАЗЕР?"], mark: "VS", art: { kind: "endoscope", p: { stage: "laser" }, zoom: 1.4 } },
    beats: [
      { type: "hook", text: "Очиқ операция ёки *лазер*?" },
      { type: "versus", text: "Солиштирамиз", left: { label: "Очиқ" }, right: { label: "Лазер" }, rows: [
        { label: "Терида кесик", l: "Бор", r: "Йўқ", win: "r" },
        { label: "Қон йўқотиш", l: "Кўпроқ", r: "Камроқ", win: "r" },
        { label: "Шифохонада", l: "Узоқроқ", r: "Қисқароқ", win: "r" },
      ], src: "Kuntz RM et al. Eur Urol 2008;53(1):160-6 (HoLEP vs open prostatectomy, RCT)" },
      { type: "point", icon: "doctor", text: "Қайси усул мос — *шифокор* ҳал қилади" },
      CTA,
    ],
  },
  test: {
    template: "test", title: "5 саволлик простата тести", brand: BRAND,
    cover: { lines: ["5 САВОЛЛИК", "ТЕСТ"], kicker: "Ўзингизни текширинг", mark: "✓", art: { kind: "checklist", p: { items: ["Тез-тез ҳожат", "Кечаси уйғониш", "Суст оқим"] }, zoom: 1.5 } },
    beats: [
      { type: "hook", sub: "Тест", text: "*5 та савол* — ўзингизни текширинг" },
      { type: "quiz", n: 1, of: 5, text: "Ҳожатдан кейин *тўлиқ бўшамагандек* туюладими?" },
      { type: "quiz", n: 2, of: 5, text: "2 соатга етмай *яна* борасизми?" },
      { type: "quiz", n: 3, of: 5, text: "Оқим *суст* ёки узилиб-узилиб келадими?" },
      { type: "quiz", n: 4, of: 5, text: "Бошлаш учун *кучанишга* тўғри келадими?" },
      { type: "quiz", n: 5, of: 5, text: "Кечаси *2 ва ундан кўп* марта турасизми?" },
      { type: "result", score: 3, of: 5, text: "Иккитадан кўп *«ҲА»* бўлса", sub: "Урологга учранг" },
      CTA,
    ],
  },
};
