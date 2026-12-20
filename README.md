# SAME — AI-Powered Academic Platform

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![React](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![AI](https://img.shields.io/badge/AI-Powered-8B5CF6)
![Status](https://img.shields.io/badge/Status-Active%20Development-success)

**SAME** süni intellekt əsaslı akademik təhsil və mühazirə idarəetmə platformasıdır.

Platforma audio və video formatında olan dərsləri avtomatik olaraq strukturlaşdırılmış yazılı mühazirələrə çevirir, riyazi düsturları tanıyır, dərsin məzmununu analiz edir və akademik qiymətləndirmə prosesini dəstəkləyir.

Layihənin əsas məqsədi müəllimlərin iş yükünü azaltmaq, tələbələrin tədris materiallarına çıxışını asanlaşdırmaq və tədris prosesinin keyfiyyətini yüksəltməkdir.

---

## 📑 Mündəricat

- [Layihə haqqında](#layihə-haqqında)
- [Əsas imkanlar](#əsas-imkanlar)
- [İstifadəçi rolları](#istifadəçi-rolları)
- [Süni intellekt](#süni-intellekt)
- [Texnologiyalar](#texnologiyalar)
- [Sistem arxitekturası](#sistem-arxitekturası)
- [Quraşdırma](#quraşdırma)
- [Konfiqurasiya](#konfiqurasiya)
- [Layihənin strukturu](#layihənin-strukturu)
- [Təhlükəsizlik və məxfilik](#təhlükəsizlik-və-məxfilik)
- [Testlər](#testlər)
- [Gələcək inkişaf planları](#gələcək-inkişaf-planları)

---

## Layihə haqqında

Ənənəvi tədris prosesində tələbələr eyni anda müəllimi dinləməli, lövhədəki məlumatları izləməli və qeydlər aparmalıdırlar. Bu isə bəzi vacib məlumatların itirilməsinə səbəb ola bilər.

SAME bu prosesi süni intellekt vasitəsilə avtomatlaşdırır.

Müəllim dərsin audio və ya video faylını platformaya yükləyir. Sistem həmin materialı analiz edərək mövzulara bölünmüş, oxunaqlı və paylaşılması mümkün olan akademik mühazirə hazırlayır.

Platforma həmçinin dərsin sillabusa uyğunluğunun təhlilinə və müəllimin tədris fəaliyyətinin qiymətləndirilməsinə kömək edir.

---

## Əsas imkanlar

### 🎙️ Avtomatik transkripsiya

- Audio və video fayllarının mətnə çevrilməsi
- Azərbaycan dilində nitqin tanınması
- Danışıq dilinin akademik mətnə uyğunlaşdırılması
- Təkrarların və artıq danışıq ifadələrinin təmizlənməsi
- Mövzular üzrə avtomatik bölmələrin yaradılması
- Vaxt göstəricili və vaxt göstəricisiz mühazirələr

### 🎥 Video və vizual analiz

- Videodan vacib kadrların seçilməsi
- Lövhədəki yazıların tanınması
- Slayd və təqdimatların analizi
- Əlyazmaların oxunması
- OCR texnologiyası ilə mətn çıxarılması
- Aşağı keyfiyyətli görüntülərin təkmilləşdirilməsi
- Vizual məlumatların müəllimin danışığı ilə müqayisəsi

### ∑ Riyazi düsturların tanınması

- Riyazi ifadələrin LaTeX formatına çevrilməsi
- Kəsrlərin və qüvvətlərin göstərilməsi
- İnteqral və törəmələrin dəstəklənməsi
- Matris və vektorların göstərilməsi
- Düsturların kontekst əsasında təhlili
- KaTeX vasitəsilə riyazi ifadələrin vizuallaşdırılması

**Nümunə**

$$
x=x_0+v_0t+\frac{at^2}{2}
$$

$$
\int_a^b f(x)\,dx=F(b)-F(a)
$$

$$
A=\begin{pmatrix}
a & b\\
c & d
\end{pmatrix}
$$

### 📚 Fənn və mühazirə idarəetməsi

- Fənn qovluqlarının yaradılması
- Qruplar üzrə dərslərin təşkili
- Mühazirələrin avtomatik adlandırılması
- Sillabusların əlavə edilməsi
- Mühazirələr arasında axtarış
- Dərslərin redaktə edilməsi
- Tələbələr üçün yadda saxlanılan mühazirələrin fənlər üzrə qruplaşdırılması

### 📊 Akademik qiymətləndirmə

- Süni intellekt əsasında ilkin qiymətləndirmə
- Sillabus və dərs məzmununun müqayisəsi
- Akademik meyarlar üzrə analiz
- Meyarlar üzrə bal və əsaslandırmalar
- Mühazirədən sübutların göstərilməsi
- Ekspert qiymətləndirməsi
- Komissiya üzvlərinin təyin edilməsi
- Yekun qiymətləndirmə hesabatının hazırlanması
- PDF formatında hesabat ixracı

> Süni intellekt tərəfindən verilən qiymətləndirmə ilkin tövsiyə xarakteri daşıyır. Yekun akademik qərar səlahiyyətli ekspertlərə məxsusdur.

### 🔗 Paylaşım sistemi

- Unikal paylaşım linklərinin yaradılması
- Paylaşım kodu ilə dərsə qoşulma
- Mühazirələrin tələbələr tərəfindən yadda saxlanılması
- Saxlanılan dərslərin avtomatik qruplaşdırılması
- Paylaşımın müəllim tərəfindən dayandırılması

### 📥 Faylların ixracı

| Format | Xüsusiyyət |
|--------|------------|
| PDF | Riyazi düsturların vizual görünüşünün qorunması |
| DOCX | Redaktə edilə bilən Word tənlikləri |
| TXT | Unicode əsaslı oxunaqlı mətn və riyazi ifadələr |

### 🎨 İstifadəçi interfeysi

- Minimalist akademik dizayn
- Açıq və qaranlıq rejim
- Mobil cihazlara uyğun interfeys
- Profil məlumatlarının idarə olunması
- İstifadəçi rollarına uyğun idarəetmə paneli
- Azərbaycan, ingilis və rus dillərində interfeys dəstəyi

---

## İstifadəçi rolları

### 👨‍🏫 Müəllim — Teacher

- Audio və video materialların yüklənməsi
- Fənn və qrupların yaradılması
- Sillabusların idarə olunması
- Mühazirələrin hazırlanması
- Tələbələrlə materialların paylaşılması
- AI qiymətləndirmə nəticələrinin izlənilməsi
- Ekspertlərin təyin edilməsi
- Hesabatların və mühazirələrin yüklənməsi

### 👨‍🎓 Tələbə — Student

- Paylaşılmış mühazirələrə qoşulma
- Mühazirələrin oxunması
- Dərslərin şəxsi siyahıya əlavə edilməsi
- Fənlər üzrə qruplaşdırılmış materiallara baxış
- Şəxsi profilin idarə olunması

### 📋 Qiymətləndirici — Reviewer

- Təyin edilmiş mühazirələrin təhlili
- AI qiymətləndirməsinin yoxlanılması
- Meyarlar üzrə balların redaktə edilməsi
- Ekspert rəylərinin əlavə olunması
- Yekun qiymətləndirmənin təsdiqlənməsi

### ⚙️ Administrator — Admin

- İstifadəçi hesablarının idarə olunması
- Ekspert hesablarının yaradılması
- Sistem konfiqurasiyasının idarə olunması

---

## Süni intellekt

SAME müxtəlif süni intellekt və kompüter görməsi texnologiyalarını vahid emal sistemində birləşdirir.

| Model və texnologiya | Təyinat |
|----------------------|---------|
| Faster-Whisper Large V3 | Nitqin mətnə çevrilməsi |
| Qwen3 4B | Mətn analizi və akademik mühazirələrin hazırlanması |
| Qwen2.5-VL 3B | Video və görüntülərin analizi |
| RapidOCR | Şəkillərdən mətn çıxarılması |
| Tesseract OCR | Azərbaycan dilində yazıların tanınması |
| OpenCV | Görüntülərin təkmilləşdirilməsi |
| Ollama | AI modellərinin lokal idarə olunması |
| KaTeX | Riyazi düsturların göstərilməsi |

