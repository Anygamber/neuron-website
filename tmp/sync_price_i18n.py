# -*- coding: utf-8 -*-
"""Sync i18n-prices.js, i18n-pages.js date, i18n.js category maps, index.html blob."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
data = json.loads((ROOT / "price-data.json").read_text(encoding="utf-8"))

# Existing UZ from i18n-prices.js (JS object literal → JSON via node)
import subprocess

node_code = r"""
const fs = require('fs');
const vm = require('vm');
const s = fs.readFileSync('i18n-prices.js', 'utf8');
const ctx = { window: {} };
vm.createContext(ctx);
vm.runInContext(s, ctx);
process.stdout.write(JSON.stringify(ctx.window.NEURON_PRICE_I18N));
"""
old_i18n = json.loads(
    subprocess.check_output(["node", "-e", node_code], cwd=str(ROOT), text=True, encoding="utf-8")
)

NEW_CAT_UZ = {
    "УЗИ и ЦДС": "UZI va CDS",
    "Хирургия": "Jarrohlik",
    "Эстетическая хирургия": "Estetik jarrohlik",
}
NEW_CAT_SHORT_UZ = {
    "УЗИ и ЦДС": "UZI",
    "Хирургия": "Jarrohlik",
    "Эстетическая хирургия": "Estetika",
}
NEW_CAT_EN = {
    "УЗИ и ЦДС": "Ultrasound and duplex",
    "Хирургия": "Surgery",
    "Эстетическая хирургия": "Aesthetic surgery",
    "Биохимические анализы": "Biochemistry",
    "Гематология и трансфузиология": "Hematology and transfusion medicine",
    "Иммунофлюоресцентный анализ и ревмопробы": "Immunofluorescence and rheumatic tests",
    "ИХЛА — гормоны, инфекции, маркеры": "CLIA — hormones, infections, markers",
    "Клинические анализы": "Clinical laboratory tests",
    "Коагулограмма": "Coagulation panel",
    "Онкомаркеры": "Tumor markers",
    "Лучевая диагностика — МРТ": "Diagnostic imaging — MRI",
    "Лучевая диагностика — МСКТ (КТ)": "Diagnostic imaging — MSCT (CT)",
    "Нейрохирургия": "Neurosurgery",
}

# Manual UZ/EN for new Russian names (and any missing)
UZ = {
    **old_i18n.get("items", {}),
    "Трепанация черепа с удалением инсульт-гематомы": "Insult-gematomani olib tashlash bilan bosh suyagi trepanatsiyasi",
    "Трепанация черепа с удалением гематомы": "Gematomani olib tashlash bilan bosh suyagi trepanatsiyasi",
    "Удаление абсцесса головного мозга": "Bosh miya xo‘ppozini olib tashlash",
    "Дренирование абсцесса головного мозга": "Bosh miya xo‘ppozini drenajlash",
    "Дренирование хронической субдуральной гематомы": "Surunkali subdural gematomani drenajlash",
    "Удаление множественных / гигантских опухолей головного мозга": "Bosh miyaning ko‘p / gigant o‘smalarini olib tashlash",
    "Аномалия Арнольда–Киари с сирингомиелией / без": "Arnold–Kiari anomaliyasi siringomiyeliya bilan / siz",
    "Пластика дефекта черепа с моделированием": "Bosh suyagi nuqsonini modellashtirish bilan plastika",
    "Пластика дефекта черепа без моделирования": "Bosh suyagi nuqsonini modellashtirishsiz plastika",
    "Пластика дефекта черепа с реконструкцией ТМО": "QMQ rekonstruksiyasi bilan bosh suyagi plastikasi",
    "Пластика дефекта черепа без реконструкции ТМО": "QMQ rekonstruksiyasisiz bosh suyagi plastikasi",
    "Шунтирующие операции на головном мозге": "Bosh miyada shuntlash operatsiyalari",
    "Дренаж по Аренту": "Arent bo‘yicha drenaj",
    "Микроваскулярная декомпрессия лицевого / тройничного нерва": "Yuz / uch shoxli nerv mikrovaskulyar dekompressiyasi",
    "Диагностическая церебральная ангиография": "Diagnostik serebral angiografiya",
    "Коронароангиография": "Koronarangiografiya",
    "Удаление супратенториальных опухолей": "Supratentorial o‘smalarni olib tashlash",
    "Удаление субтенториальных опухолей": "Subtentorial o‘smalarni olib tashlash",
    "Трансназальное удаление аденом гипофиза": "Gipofiz adenomasini transnazal olib tashlash",
    "Удаление новообразований ствола головного мозга": "Bosh miya ustuni o‘smalarini olib tashlash",
    "Клипирование аневризм сосудов / блокирование и резекция АВМ": "Tomir anevrizmalarini kliplash / AVM bloklash va rezeksiya",
    "ЭИКМА": "EIKMA",
    "Хирургия эпилепсии": "Epilepsiya jarrohligi",
    "Вентрикулоперитонеальное шунтирование (1, 2, 3)": "Ventrikuloperitoneal shuntlash (1, 2, 3)",
    "Сакральная блокада": "Sakral blokada",
    "Внутрисуставная блокада крупных суставов": "Yirik bo‘g‘imlar ichi blokadasi",
    "Биопсия позвонков": "Umurtqa biopsiyasi",
    "Открытая биопсия позвоночника": "Umurtqa pog‘onasining ochiq biopsiyasi",
    "Блокада под контролем ЭОП (1, 2, 3 сегмента)": "EOP nazorati ostida blokada (1, 2, 3 segment)",
    "Радиочастотная абляция (1, 2, 3 сегмента)": "Radiochastota ablyatsiyasi (1, 2, 3 segment)",
    "Вертебропластика (1, 2, 3 позвонка)": "Vertebroplastika (1, 2, 3 umurtqa)",
    "Традиционная / микро / эндоскопическая дискэктомия": "An‘anaviy / mikro / endoskopik diskektomiya",
    "Эндоскопическое удаление грыжи диска": "Disk churrasini endoskopik olib tashlash",
    "Удаление опухолей спинного мозга / позвоночника (1–3 ст. сложности)": "Orqa miya / umurtqa o‘smalarini olib tashlash (1–3 murakkablik)",
    "Декомпрессивная ламинэктомия с фиксацией ТПФ-системой №1–3": "TPF tizimi №1–3 bilan dekompressiv laminaktomiya",
    "Холодноплазменная нуклеопластика": "Sovuq plazmali nukleoplastika",
    "Удаление опухоли крестца с пельвиопластикой (1–3 кат.)": "Pelvioplastika bilan dumg‘aza o‘smasini olib tashlash (1–3 kat.)",
    "Невротизация малоберцового / лицевого / периферических нервов": "Kichik boldir / yuz / periferik nervlar nevrotizatsiyasi",
    "Каротидная эндартериоэктомия": "Karotid endarterektomiya",
    "Декомпрессивная трепанация черепа": "Dekompressiv bosh suyagi trepanatsiyasi",
    "Кифопластика (1–3 позвонка)": "Kifoplastika (1–3 umurtqa)",
    "Выведение колостом, илеостом без лапаротомии": "Laparotomiyasiz kolostoma, ileostoma chiqarish",
    "Удаление эхинококковых кист печени": "Jigar exinokokk kistalarini olib tashlash",
    "Удаление эхинококковых кист органов брюшной полости": "Qorin bo‘shlig‘i a‘zolari exinokokk kistalarini olib tashlash",
    "Гемиколэктомия правосторонняя без анастомоза": "O‘ng tomonlama gemikolektomiya, anastomozsiz",
    "Гемиколэктомия левосторонняя без анастомоза": "Chap tomonlama gemikolektomiya, anastomozsiz",
    "Сигмоидэктомия с десцендо-ректальным анастомозом": "Deskendo-rektal anastomozli sigmoidektomiya",
    "Холецистэктомия открытая (1 ст.)": "Ochiq xoletsistektomiya (1-daraja)",
    "Холецистэктомия открытая (2 ст.)": "Ochiq xoletsistektomiya (2-daraja)",
    "Холецистэктомия + холедохолитотомия открытая (1 ст.)": "Ochiq xoletsistektomiya + xoledoxolitotomiya (1-daraja)",
    "Холецистэктомия + холедохолитотомия открытая (2 ст.)": "Ochiq xoletsistektomiya + xoledoxolitotomiya (2-daraja)",
    "Паховая / пахово-мошоночная грыжа (без сетки / с сеткой)": "Chov / chov-moyak churrasi (to‘rsiz / to‘r bilan)",
    "Вентральная грыжа открытая (до 15 см / до 30 см, с сеткой / без)": "Ochiq ventral churra (15 sm / 30 sm gacha, to‘r bilan / siz)",
    "Аппендэктомия открытая (I–II ст. / местный / диффузный перитонит)": "Ochiq appendektomiya (I–II dar. / mahalliy / diffuz peritonit)",
    "Ушивание прободной язвы желудка и ДПК": "Oshqozon va o‘n ikki barmoqli ichak teshilgan yarasini tikish",
    "Резекция желудка открытая": "Ochiq oshqozon rezeksiyasi",
    "Лапароскопическая холецистэктомия": "Laparoskopik xoletsistektomiya",
    "Лапароскопическая аппендэктомия": "Laparoskopik appendektomiya",
    "Лапароскопическая герниопластика (TAPP, IPOM)": "Laparoskopik gernioplastika (TAPP, IPOM)",
    "Лапароскопическая резекция желудка / гастрошунтирование": "Laparoskopik oshqozon rezeksiyasi / gastroshuntlash",
    "Видеоторакоскопические операции (тимэктомия, резекция)": "Videotorakoskopik operatsiyalar (timektomiya, rezeksiya)",
    "Лобэктомия / билобэктомия / пневмонэктомия": "Lobektomiya / bilobektomiya / pnevmonaktomiya",
    "Стентирование артерий (ангиография)": "Arteriyalarni stentlash (angiografiya)",
    "Абдоминопластика I категории": "Abdominoplastika I toifa",
    "Абдоминопластика II категории": "Abdominoplastika II toifa",
    "Абдоминопластика III категории": "Abdominoplastika III toifa",
    "Абдоминопластика + Vaser (васер) (область живота)": "Abdominoplastika + Vaser (васер) (qorin sohasi)",
    "Миниабдоминопластика": "Miniabdominoplastika",
    "Липосакция, одна зона": "Liposaksiya, bitta zona",
    "Липосакция подбородка Vaser (васер) I категории": "Iyak liposaksiyasi Vaser (васер) I toifa",
    "Липосакция подбородка Vaser (васер) II категории": "Iyak liposaksiyasi Vaser (васер) II toifa",
    "Липосакция холки Vaser (васер)": "Ensa (xolka) liposaksiyasi Vaser (васер)",
    "Липосакция наружной части бедра Vaser (васер) I категории": "Son tashqi qismi liposaksiyasi Vaser (васер) I toifa",
    "Липосакция наружной части бедра Vaser (васер) II категории": "Son tashqi qismi liposaksiyasi Vaser (васер) II toifa",
    "Липосакция внутренней части бедра Vaser (васер)": "Son ichki qismi liposaksiyasi Vaser (васер)",
    "Липосакция задне-боковой части бедра Vaser (васер)": "Son orqa-yon qismi liposaksiyasi Vaser (васер)",
    "Липосакция колен Vaser (васер) I категории": "Tizza liposaksiyasi Vaser (васер) I toifa",
    "Липосакция колен Vaser (васер) II категории": "Tizza liposaksiyasi Vaser (васер) II toifa",
    "Липосакция бёдер полностью 360° Vaser (васер)": "Sonlar to‘liq 360° liposaksiyasi Vaser (васер)",
    "Липосакция рук, одна зона Vaser (васер)": "Qo‘l liposaksiyasi, bitta zona Vaser (васер)",
    "Липосакция рук, наружная зона Vaser (васер)": "Qo‘l liposaksiyasi, tashqi zona Vaser (васер)",
    "Липосакция рук полностью 360° Vaser (васер)": "Qo‘llar to‘liq 360° liposaksiyasi Vaser (васер)",
    "Липосакция спины (лопаточная, подлопаточная части)": "Orqa liposaksiyasi (kurak, kurak osti)",
    "Липосакция лобковой области Vaser (васер)": "Qovuq sohasi liposaksiyasi Vaser (васер)",
    "Липосакция БЛОК А 360 Vibro (живот, бока, спина, «крылья ангела»)": "Liposaksiya BLOK A 360 Vibro (qorin, yonlar, orqa, «farishta qanotlari»)",
    "Липосакция БЛОК А 360 Vaser (васер) (живот, бока, спина, «крылья ангела»)": "Liposaksiya BLOK A 360 Vaser (васер) (qorin, yonlar, orqa, «farishta qanotlari»)",
    "Липосакция БЛОК Б (БЛОК А + липофилинг ягодиц)": "Liposaksiya BLOK B (BLOK A + dumbalarga lipofilling)",
    "БЛОК А + абдоминопластика (в подарок липосакция подбородка)": "BLOK A + abdominoplastika (iyak liposaksiyasi sovg‘a)",
    "Липосакция 360, абдоминопластика, липофилинг ягодиц": "Liposaksiya 360, abdominoplastika, dumbalarga lipofilling",
    "Верхняя блефаропластика I категории": "Yuqori blefaroplastika I toifa",
    "Верхняя блефаропластика II категории": "Yuqori blefaroplastika II toifa",
    "Нижняя блефаропластика": "Pastki blefaroplastika",
    "Круговая блефаропластика": "Aylanma blefaroplastika",
    "Сангапури": "Sangapuri",
    "Эпикантопластика": "Epikantoplastika",
    "Отопластика": "Otoplastika",
    "Пластика мочек уха": "Quloq yumaloqlarini plastika",
    "SMAS-подтяжка лица I / II / III категории": "SMAS yuz tortish I / II / III toifa",
    "Удаление комков Биша": "Bisha to‘plamlarini olib tashlash",
    "Удаление атеромы": "Ateromani olib tashlash",
    "Аугментационная маммопластика (увеличение груди)": "Augmentatsion mammoplastika (ko‘krak kattalashtirish)",
    "Аугментационная маммопластика периареолярно": "Augmentatsion mammoplastika periareolyar",
    "Мастопексия (подтяжка груди) I / II / III категории": "Mastopeksiya (ko‘krak tortish) I / II / III toifa",
    "Мастопексия с имплантами": "Implantlar bilan mastopeksiya",
    "Редукционная маммопластика": "Reduksion mammoplastika",
    "Удаление имплантов молочной железы": "Sut bezi implantlarini olib tashlash",
    "Гинекомастия истинная (2 железы)": "Chin ginekomastiya (2 bez)",
    "Гинекомастия истинная (1 железа)": "Chin ginekomastiya (1 bez)",
    "Гинекомастия ложная": "Yolg‘on ginekomastiya",
    "Уменьшение малых половых губ": "Kichik jinsiy lablarini kichraytirish",
    "Уменьшение больших половых губ": "Katta jinsiy lablarini kichraytirish",
    "Наркоз (газовый)": "Narkoz (gazli)",
    "Стационар (койко-день)": "Statsionar (ko‘yka-kun)",
    "Реанимация (койко-день)": "Reanimatsiya (ko‘yka-kun)",
    "УЗИ печени и желчного пузыря": "Jigar va o‘t pufagi UZI",
    "УЗИ органов брюшной полости (комплексное)": "Qorin bo‘shlig‘i a‘zolari UZI (kompleks)",
    "УЗИ одного органа брюшной полости / поджелудочной / селезёнки / почек": "Bitta qorin a‘zosi / oshqozon osti / taloq / buyrak UZI",
    "УЗИ матки и придатков абдоминально": "Bachadon va qo‘shimchalar UZI (abdominal)",
    "УЗИ беременности": "Homiladorlik UZI",
    "УЗИ-скрининг беременности": "Homiladorlik UZI-skriningi",
    "3D УЗИ беременности": "Homiladorlik 3D UZI",
    "Допплер беременности": "Homiladorlik doppleri",
    "УЗИ-фолликулометрия": "UZI-follikulometriya",
    "УЗИ молочной железы / слюнных желёз / щитовидной железы": "Sut bezi / so‘lak bezlari / qalqonsimon bez UZI",
    "УЗИ простаты / мочевого пузыря / мошонки / подкожной клетчатки": "Prostata / siydik pufagi / moyak / teri osti to‘qimasi UZI",
    "Эхокардиография (УЗИ сердца)": "Exokardiografiya (yurak UZI)",
    "ЦДС БЦС (сонных артерий)": "BTS CDS (uyqu arteriyalari)",
    "ЦДС верхних конечностей": "Yuqori oyoq-qo‘llar CDS",
    "ЦДС нижних конечностей": "Pastki oyoq-qo‘llar CDS",
}

EN = {
    "Трепанация черепа с удалением инсульт-гематомы": "Craniotomy for stroke hematoma removal",
    "Трепанация черепа с удалением гематомы": "Craniotomy for hematoma removal",
    "Удаление абсцесса головного мозга": "Brain abscess removal",
    "Дренирование абсцесса головного мозга": "Brain abscess drainage",
    "Дренирование хронической субдуральной гематомы": "Drainage of chronic subdural hematoma",
    "Удаление множественных / гигантских опухолей головного мозга": "Removal of multiple / giant brain tumors",
    "Аномалия Арнольда–Киари с сирингомиелией / без": "Arnold–Chiari malformation with / without syringomyelia",
    "Пластика дефекта черепа с моделированием": "Cranioplasty with modeling",
    "Пластика дефекта черепа без моделирования": "Cranioplasty without modeling",
    "Пластика дефекта черепа с реконструкцией ТМО": "Cranioplasty with dural reconstruction",
    "Пластика дефекта черепа без реконструкции ТМО": "Cranioplasty without dural reconstruction",
    "Шунтирующие операции на головном мозге": "Brain shunt surgery",
    "Дренаж по Аренту": "Arendt drainage",
    "Микроваскулярная декомпрессия лицевого / тройничного нерва": "Microvascular decompression of facial / trigeminal nerve",
    "Диагностическая церебральная ангиография": "Diagnostic cerebral angiography",
    "Коронароангиография": "Coronary angiography",
    "Удаление супратенториальных опухолей": "Removal of supratentorial tumors",
    "Удаление субтенториальных опухолей": "Removal of infratentorial tumors",
    "Трансназальное удаление аденом гипофиза": "Transnasal removal of pituitary adenoma",
    "Удаление новообразований ствола головного мозга": "Removal of brainstem tumors",
    "Клипирование аневризм сосудов / блокирование и резекция АВМ": "Aneurysm clipping / AVM occlusion and resection",
    "ЭИКМА": "EC-IC bypass (EICMA)",
    "Хирургия эпилепсии": "Epilepsy surgery",
    "Вентрикулоперитонеальное шунтирование (1, 2, 3)": "Ventriculoperitoneal shunt (stages 1–3)",
    "Сакральная блокада": "Sacral nerve block",
    "Внутрисуставная блокада крупных суставов": "Intra-articular block of large joints",
    "Биопсия позвонков": "Vertebral biopsy",
    "Открытая биопсия позвоночника": "Open spinal biopsy",
    "Блокада под контролем ЭОП (1, 2, 3 сегмента)": "Fluoroscopy-guided block (1–3 segments)",
    "Радиочастотная абляция (1, 2, 3 сегмента)": "Radiofrequency ablation (1–3 segments)",
    "Вертебропластика (1, 2, 3 позвонка)": "Vertebroplasty (1–3 vertebrae)",
    "Традиционная / микро / эндоскопическая дискэктомия": "Open / micro / endoscopic discectomy",
    "Эндоскопическое удаление грыжи диска": "Endoscopic disc herniation removal",
    "Удаление опухолей спинного мозга / позвоночника (1–3 ст. сложности)": "Spinal cord / spine tumor removal (complexity 1–3)",
    "Декомпрессивная ламинэктомия с фиксацией ТПФ-системой №1–3": "Decompressive laminectomy with pedicle-screw fixation №1–3",
    "Холодноплазменная нуклеопластика": "Cold plasma nucleoplasty",
    "Удаление опухоли крестца с пельвиопластикой (1–3 кат.)": "Sacral tumor removal with pelvioplasty (cat. 1–3)",
    "Невротизация малоберцового / лицевого / периферических нервов": "Neurotization of peroneal / facial / peripheral nerves",
    "Каротидная эндартериоэктомия": "Carotid endarterectomy",
    "Декомпрессивная трепанация черепа": "Decompressive craniectomy",
    "Кифопластика (1–3 позвонка)": "Kyphoplasty (1–3 vertebrae)",
    "Выведение колостом, илеостом без лапаротомии": "Colostomy / ileostomy without laparotomy",
    "Удаление эхинококковых кист печени": "Removal of hepatic echinococcal cysts",
    "Удаление эхинококковых кист органов брюшной полости": "Removal of abdominal echinococcal cysts",
    "Гемиколэктомия правосторонняя без анастомоза": "Right hemicolectomy without anastomosis",
    "Гемиколэктомия левосторонняя без анастомоза": "Left hemicolectomy without anastomosis",
    "Сигмоидэктомия с десцендо-ректальным анастомозом": "Sigmoidectomy with descendorectal anastomosis",
    "Холецистэктомия открытая (1 ст.)": "Open cholecystectomy (grade 1)",
    "Холецистэктомия открытая (2 ст.)": "Open cholecystectomy (grade 2)",
    "Холецистэктомия + холедохолитотомия открытая (1 ст.)": "Open cholecystectomy + choledocholithotomy (grade 1)",
    "Холецистэктомия + холедохолитотомия открытая (2 ст.)": "Open cholecystectomy + choledocholithotomy (grade 2)",
    "Паховая / пахово-мошоночная грыжа (без сетки / с сеткой)": "Inguinal / inguinoscrotal hernia (without / with mesh)",
    "Вентральная грыжа открытая (до 15 см / до 30 см, с сеткой / без)": "Open ventral hernia (up to 15 / 30 cm, with / without mesh)",
    "Аппендэктомия открытая (I–II ст. / местный / диффузный перитонит)": "Open appendectomy (grade I–II / local / diffuse peritonitis)",
    "Ушивание прободной язвы желудка и ДПК": "Suture of perforated gastric / duodenal ulcer",
    "Резекция желудка открытая": "Open gastric resection",
    "Лапароскопическая холецистэктомия": "Laparoscopic cholecystectomy",
    "Лапароскопическая аппендэктомия": "Laparoscopic appendectomy",
    "Лапароскопическая герниопластика (TAPP, IPOM)": "Laparoscopic hernia repair (TAPP, IPOM)",
    "Лапароскопическая резекция желудка / гастрошунтирование": "Laparoscopic gastric resection / gastric bypass",
    "Видеоторакоскопические операции (тимэктомия, резекция)": "VATS procedures (thymectomy, resection)",
    "Лобэктомия / билобэктомия / пневмонэктомия": "Lobectomy / bilobectomy / pneumonectomy",
    "Стентирование артерий (ангиография)": "Arterial stenting (angiography)",
    "Абдоминопластика I категории": "Abdominoplasty category I",
    "Абдоминопластика II категории": "Abdominoplasty category II",
    "Абдоминопластика III категории": "Abdominoplasty category III",
    "Абдоминопластика + Vaser (васер) (область живота)": "Abdominoplasty + VASER (abdomen)",
    "Миниабдоминопластика": "Mini-abdominoplasty",
    "Липосакция, одна зона": "Liposuction, one zone",
    "Липосакция подбородка Vaser (васер) I категории": "VASER chin liposuction category I",
    "Липосакция подбородка Vaser (васер) II категории": "VASER chin liposuction category II",
    "Липосакция холки Vaser (васер)": "VASER buffalo-hump liposuction",
    "Липосакция наружной части бедра Vaser (васер) I категории": "VASER outer thigh liposuction category I",
    "Липосакция наружной части бедра Vaser (васер) II категории": "VASER outer thigh liposuction category II",
    "Липосакция внутренней части бедра Vaser (васер)": "VASER inner thigh liposuction",
    "Липосакция задне-боковой части бедра Vaser (васер)": "VASER posterolateral thigh liposuction",
    "Липосакция колен Vaser (васер) I категории": "VASER knee liposuction category I",
    "Липосакция колен Vaser (васер) II категории": "VASER knee liposuction category II",
    "Липосакция бёдер полностью 360° Vaser (васер)": "VASER 360° full thigh liposuction",
    "Липосакция рук, одна зона Vaser (васер)": "VASER arm liposuction, one zone",
    "Липосакция рук, наружная зона Vaser (васер)": "VASER arm liposuction, outer zone",
    "Липосакция рук полностью 360° Vaser (васер)": "VASER 360° full arm liposuction",
    "Липосакция спины (лопаточная, подлопаточная части)": "Back liposuction (scapular / subscapular)",
    "Липосакция лобковой области Vaser (васер)": "VASER pubic liposuction",
    "Липосакция БЛОК А 360 Vibro (живот, бока, спина, «крылья ангела»)": "Block A 360 Vibro liposuction (abdomen, flanks, back, angel wings)",
    "Липосакция БЛОК А 360 Vaser (васер) (живот, бока, спина, «крылья ангела»)": "Block A 360 VASER liposuction (abdomen, flanks, back, angel wings)",
    "Липосакция БЛОК Б (БЛОК А + липофилинг ягодиц)": "Block B liposuction (Block A + gluteal lipofilling)",
    "БЛОК А + абдоминопластика (в подарок липосакция подбородка)": "Block A + abdominoplasty (chin liposuction included)",
    "Липосакция 360, абдоминопластика, липофилинг ягодиц": "360 liposuction, abdominoplasty, gluteal lipofilling",
    "Верхняя блефаропластика I категории": "Upper blepharoplasty category I",
    "Верхняя блефаропластика II категории": "Upper blepharoplasty category II",
    "Нижняя блефаропластика": "Lower blepharoplasty",
    "Круговая блефаропластика": "Circumferential blepharoplasty",
    "Сангапури": "Singapore eyelid surgery",
    "Эпикантопластика": "Epicanthoplasty",
    "Отопластика": "Otoplasty",
    "Пластика мочек уха": "Earlobeplasty",
    "SMAS-подтяжка лица I / II / III категории": "SMAS facelift categories I / II / III",
    "Удаление комков Биша": "Buccal fat pad removal",
    "Удаление атеромы": "Atheroma removal",
    "Аугментационная маммопластика (увеличение груди)": "Augmentation mammoplasty",
    "Аугментационная маммопластика периареолярно": "Periareolar augmentation mammoplasty",
    "Мастопексия (подтяжка груди) I / II / III категории": "Mastopexy categories I / II / III",
    "Мастопексия с имплантами": "Mastopexy with implants",
    "Редукционная маммопластика": "Reduction mammoplasty",
    "Удаление имплантов молочной железы": "Breast implant removal",
    "Гинекомастия истинная (2 железы)": "True gynecomastia (both glands)",
    "Гинекомастия истинная (1 железа)": "True gynecomastia (one gland)",
    "Гинекомастия ложная": "Pseudogynecomastia",
    "Уменьшение малых половых губ": "Labia minora reduction",
    "Уменьшение больших половых губ": "Labia majora reduction",
    "Наркоз (газовый)": "General anesthesia (gas)",
    "Стационар (койко-день)": "Inpatient stay (bed-day)",
    "Реанимация (койко-день)": "ICU stay (bed-day)",
    "УЗИ печени и желчного пузыря": "Ultrasound of liver and gallbladder",
    "УЗИ органов брюшной полости (комплексное)": "Complete abdominal ultrasound",
    "УЗИ одного органа брюшной полости / поджелудочной / селезёнки / почек": "Ultrasound of one abdominal organ / pancreas / spleen / kidneys",
    "УЗИ матки и придатков абдоминально": "Abdominal ultrasound of uterus and adnexa",
    "УЗИ беременности": "Obstetric ultrasound",
    "УЗИ-скрининг беременности": "Pregnancy ultrasound screening",
    "3D УЗИ беременности": "3D obstetric ultrasound",
    "Допплер беременности": "Obstetric Doppler",
    "УЗИ-фолликулометрия": "Ultrasound folliculometry",
    "УЗИ молочной железы / слюнных желёз / щитовидной железы": "Breast / salivary / thyroid ultrasound",
    "УЗИ простаты / мочевого пузыря / мошонки / подкожной клетчатки": "Prostate / bladder / scrotum / soft-tissue ultrasound",
    "Эхокардиография (УЗИ сердца)": "Echocardiography",
    "ЦДС БЦС (сонных артерий)": "Carotid duplex ultrasound",
    "ЦДС верхних конечностей": "Upper-limb duplex ultrasound",
    "ЦДС нижних конечностей": "Lower-limb duplex ultrasound",
}

# Pull EN from current index embed for old items
html = (ROOT / "index.html").read_text(encoding="utf-8")
hm = re.search(r"window\.NEURON_PRICES\s*=\s*(\{.*?\});\s*</script>", html, re.S)
old_embed = json.loads(hm.group(1)) if hm else {"items": []}
for it in old_embed.get("items", []):
    name = it.get("name_ru") or it.get("name")
    if name and it.get("name_en") and name not in EN:
        EN[name] = it["name_en"]
    if name and it.get("name_uz") and name not in UZ:
        UZ[name] = it["name_uz"]

missing_uz = [i["name"] for i in data["items"] if i["name"] not in UZ]
missing_en = [i["name"] for i in data["items"] if i["name"] not in EN]
if missing_uz:
    print("MISSING UZ", len(missing_uz))
    for n in missing_uz[:20]:
        print(" ", n)
if missing_en:
    print("MISSING EN", len(missing_en))
    for n in missing_en[:20]:
        print(" ", n)
if missing_uz or missing_en:
    raise SystemExit("fill missing translations")

# Build i18n-prices.js
cats = dict(old_i18n.get("categories", {}))
cats.update(NEW_CAT_UZ)
short = dict(old_i18n.get("short", {}))
short.update(NEW_CAT_SHORT_UZ)
# Keep only items that exist in catalog (+ keep unused old keys? keep all UZ we have for safety)
item_names = {i["name"] for i in data["items"]}
items_uz = {k: v for k, v in UZ.items() if k in item_names}

i18n_obj = {"categories": cats, "short": short, "items": items_uz}
(ROOT / "i18n-prices.js").write_text(
    "/**\n * Uzbek translations for NeurON price catalog (RU name → UZ Latin).\n */\n"
    "window.NEURON_PRICE_I18N = "
    + json.dumps(i18n_obj, ensure_ascii=False, indent=2)
    + ";\n",
    encoding="utf-8",
)

# Enrich items for index.html
enriched_items = []
for it in data["items"]:
    name = it["name"]
    cat = it["category"]
    enriched_items.append(
        {
            "category": cat,
            "name": name,
            "price": it["price"],
            "name_ru": name,
            "name_uz": UZ[name],
            "name_en": EN[name],
            "category_ru": cat,
            "category_uz": cats.get(cat, cat),
            "category_en": NEW_CAT_EN.get(cat, cat),
        }
    )
enriched = {
    "updated": data["updated"],
    "currency": data["currency"],
    "categories": data["categories"],
    "items": enriched_items,
}
blob = "window.NEURON_PRICES = " + json.dumps(enriched, ensure_ascii=False, separators=(",", ":")) + ";"
html2, n = re.subn(
    r"window\.NEURON_PRICES\s*=\s*\{.*?\};",
    blob,
    html,
    count=1,
    flags=re.S,
)
if n != 1:
    raise SystemExit(f"index replace count={n}")
# Date in visible lead (fallback text)
html2 = html2.replace("09.09.2026", "30.11.2026")
(ROOT / "index.html").write_text(html2, encoding="utf-8")

# i18n-pages.js dates
pages = (ROOT / "i18n-pages.js").read_text(encoding="utf-8")
pages2 = pages.replace("09.09.2026", "30.11.2026")
(ROOT / "i18n-pages.js").write_text(pages2, encoding="utf-8")

# i18n.js EN + RU short maps for new categories
i18n = (ROOT / "i18n.js").read_text(encoding="utf-8")
old_en_block = '''      const enMap = {
        "Биохимические анализы": "Biochemistry",
        "Гематология и трансфузиология": "Hematology",
        "Иммунофлюоресцентный анализ и ревмопробы": "Immunology",
        "ИХЛА — гормоны, инфекции, маркеры": "Hormones / IHLA",
        "Клинические анализы": "Clinical labs",
        "Коагулограмма": "Coagulation",
        "Онкомаркеры": "Tumor markers",
        "Лучевая диагностика — МРТ": "MRI",
        "Лучевая диагностика — МСКТ (КТ)": "MSCT",
        "Нейрохирургия": "Neurosurgery"
      };'''
new_en_block = '''      const enMap = {
        "Биохимические анализы": "Biochemistry",
        "Гематология и трансфузиология": "Hematology",
        "Иммунофлюоресцентный анализ и ревмопробы": "Immunology",
        "ИХЛА — гормоны, инфекции, маркеры": "Hormones / IHLA",
        "Клинические анализы": "Clinical labs",
        "Коагулограмма": "Coagulation",
        "Онкомаркеры": "Tumor markers",
        "УЗИ и ЦДС": "Ultrasound",
        "Лучевая диагностика — МРТ": "MRI",
        "Лучевая диагностика — МСКТ (КТ)": "MSCT",
        "Нейрохирургия": "Neurosurgery",
        "Хирургия": "Surgery",
        "Эстетическая хирургия": "Aesthetic surgery"
      };'''
old_ru_block = '''        const ruShort = {
          "Биохимические анализы": "Биохимия",
          "Гематология и трансфузиология": "Гематология",
          "Иммунофлюоресцентный анализ и ревмопробы": "Иммунология",
          "ИХЛА — гормоны, инфекции, маркеры": "ИХЛА / гормоны",
          "Клинические анализы": "Клиника",
          "Коагулограмма": "Коагулограмма",
          "Онкомаркеры": "Онкомаркеры",
          "Лучевая диагностика — МРТ": "МРТ",
          "Лучевая диагностика — МСКТ (КТ)": "МСКТ",
          "Нейрохирургия": "Нейрохирургия"
        };'''
new_ru_block = '''        const ruShort = {
          "Биохимические анализы": "Биохимия",
          "Гематология и трансфузиология": "Гематология",
          "Иммунофлюоресцентный анализ и ревмопробы": "Иммунология",
          "ИХЛА — гормоны, инфекции, маркеры": "ИХЛА / гормоны",
          "Клинические анализы": "Клиника",
          "Коагулограмма": "Коагулограмма",
          "Онкомаркеры": "Онкомаркеры",
          "УЗИ и ЦДС": "УЗИ",
          "Лучевая диагностика — МРТ": "МРТ",
          "Лучевая диагностика — МСКТ (КТ)": "МСКТ",
          "Нейрохирургия": "Нейрохирургия",
          "Хирургия": "Хирургия",
          "Эстетическая хирургия": "Эстетика"
        };'''
if old_en_block not in i18n or old_ru_block not in i18n:
    raise SystemExit("i18n.js blocks not found")
i18n = i18n.replace(old_en_block, new_en_block).replace(old_ru_block, new_ru_block)
(ROOT / "i18n.js").write_text(i18n, encoding="utf-8")

print("synced i18n-prices, i18n-pages, i18n.js, index.html")
print("items", len(enriched_items), "uz", len(items_uz))
