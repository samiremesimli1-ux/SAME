# Sünbül — AI Lecture-to-Notes

Azərbaycan dilində mühazirələrin transkripsiyası, mövzu əsaslı konspektə çevrilməsi, videodakı yazıların analizi və BDU rubrikası üzrə sübut əsaslı qiymətləndirməyə kömək edən pilot full-stack veb tətbiq.

**Paket real API, məlumat bazası, frontend build və lokal AI inteqrasiyası ehtiva edir.** Bu mühitdə faktiki model inference və 5 GB/90 dəqiqə yük testi aparılmayıb; kommersiya istifadəsinə sertifikatlaşdırılmayıb. AI modullarında saxta demo nəticəsi və təsadüfi bal yoxdur. Model və ya fayl emalı alınmazsa job failed olur.

## Windows — işə salmaq
1. ZIP-i çıxarın, Sunbul qovluğuna daxil olun.
2. Python 3.12, FFmpeg (ffmpeg və ffprobe PATH-də), Ollama quraşdırın. Ollama proqramının işlədiyini yoxlayın. RTX 5060 üçün uyğun NVIDIA sürücüsü və CTranslate2-nin tələb etdiyi CUDA/cuDNN runtime-ları ayrıca gərəkdir; təkcə nvidia-smi-dəki CUDA versiyası buna zəmanət deyil.
3. setup-windows.bat işə salın. Python kitabxanaları və Qwen modelləri internetdən endirilir. Faster-Whisper modeli ilk emalda avtomatik endirilir. Bunlar böyük disk və vaxt tələb edə bilər.
4. start-windows.bat işə salın. İlk dəfə .env faylı və təsadüfi müəllim dəvət kodu yaradılır. Terminalda və .env-də kodu görün. Kodu açıq paylaşmayın.
5. Brauzerdə http://127.0.0.1:8000 açın. Qeydiyyatdan keçin. Müəllim üçün dəvət kodu, tələbə üçün adi hesab lazımdır.
6. Müəllim hesabından yeni mühazirə yaradın, audio/video və lazım olduqda sillabus mətnini/PDF-i əlavə edin.
7. Media emal olunduqdan sonra konspekti yoxlayın və düzəliş edin. Paylaş düyməsi qeydiyyatlı tələbə üçün link yaradır. Tələbə linki açıb öz hesabı ilə daxil olur.

Frontend əvvəlcədən build edilib; Node.js işlətməyə ehtiyac yoxdur. Frontend kodunu dəyişmək üçün:
    cd frontend
    npm ci
    npm run build

### GPU alınmadıqda
.env daxilində:
    ASR_DEVICE=cpu
    ASR_COMPUTE=int8
Serveri yenidən başladın. CPU yavaş ola bilər. GPU 8 GB üçün Ollama modeli hər sorğudan sonra boşaltmağa çalışır, lakin VRAM sərfiyyatı sistemə və uzun kontekstə bağlıdır. İlk test üçün 1–3 dəqiqəlik materialdan başlayın. Model dəyişmək üçün ASR_MODEL, TEXT_MODEL, VISION_MODEL parametrlərini dəyişin.

Linux: FFmpeg, Python 3.12, Ollama quraşdırın, Ollama işlək vəziyyətdə ./setup-linux.sh, sonra ./start-linux.sh.

### Qiymətləndirici hesabı
Administrator terminalda ekspert yaradır:
    .venv\Scripts\python.exe -m backend.manage create-user --role reviewer --email ekspert@example.org --name "Ekspert"
Linux-da .venv/bin/python istifadə edin. Şifrə interaktiv soruşulur. Müəllim qiymətləndirmə səhifəsində ekspertin e-poçtunu daxil edərək maksimum üç komissiya üzvü təyin edə bilər. Təyin edilməyən ekspert başqa mühazirələrə giriş almır.

AI bal təklif edir. Yekun yalnız bütün 16 meyar insan tərəfindən əsaslandırılmış şəkildə yoxlanıldıqdan sonra hesablanır. Komissiyanın üç fərdi balı ayrı saxlanılır; tam ədədə yuvarlaq orta hesablanır. AI və ekspert balları heç vaxt bir-birinin üzərinə yazılmır.

## Texniki xüsusiyyətlər
- React/Vite UI, KaTeX düstur renderi, responsiv layout; AZ əsas interfeys, EN/RU əsas naviqasiya və giriş tərcüməsi.
- FastAPI, SQLite WAL, qalıcı media qovluğu, DB-də davamlı job queue.
- Hər media 5,000,000,000 bayt və 90 dəqiqə. FFprobe ilə həqiqi müddət və media axını yoxlanır. 8 MiB hissəli upload; offset DB-də saxlanılır, eyni faylı yenidən seçib davam etmək mümkündür. Hesab üçün standart 15 GB orijinal media kvotası və boş disk rezervi. 5 GB/dərs limiti; bir neçə dərsin cəmi 5 GB deyil.
- Faster-Whisper multilingual ASR, VAD, FFmpeg səs filtrləri, mənbə segmentləri, orijinal və düzəldilmiş transkript. Opsional Pyannote diarization: requirements-diarization.txt ayrıca quraşdırılır, modelin şərtlərinə razılıq və HF token lazımdır. Anonim speaker ID müəllim/tələbə kimliyini təsdiqləmir.
- Hər 60 saniyə və səhnə keçidlərindən maksimum 120 görüntü seçilir; lokal vision model lövhə, slayd, qrafik, mətn, düstur və kodu oxuyur. Hər vizual zamanla əlaqələnir. Qeyri-müəyyən görüntü işarələnir. Bu sampling bütün kadrları əhatə etməyə zəmanət vermir.
- Qwen uzun transkripti hissələrə bölərək mövzu əsaslı əhatəli konspekt, sual-cavab və müşahidələr hazırlayır. Mənbə ID-ləri yoxlanılır. AI semantik doğruluğu ekspert yoxlamalıdır.
- WER/CER yalnız insan etalon mətni ilə hesablanır, maksimum 5 dəq. aralıq. Audio RMS və klipinq metrikləri müşahidədir, rəsmi nitq balı deyil.
- BDU 5 bölmə, 16 meyar, dəqiq bal intervalları, sillabus müqayisəsi, 100 bal, səviyyələr, üç üzvlü komissiya. 3.2/3.3/5.2 insan müşahidəsi tələb edir; elmi mənbə və sillabus yoxdursa müvafiq meyarlar qiymətləndirilmir. Çatışmayan bal 0 deyildir.
- Tələbəyə yalnız paylaşılan konspekt və tədris vizualları açılır; ilkin transkript, media və qiymətləndirmə bağlıdır. Paylaşım ləğv edilərsə əvvəlki icazələr silinir.
- Konspekt redaktə versiyaları, PDF, DOCX, PPTX, TXT ixracı. Düsturların LaTeX mətni saxlanılır, web-də render edilir; ofis ixracında native equation deyil.
- Emal bitdikdən sonra video, audio və kadr faylları 24 saat saxlanılır. Avtomatik silinmə mühazirə mətnini və hesabatı saxlayır. Tam silmə bütün qeyd və törəmə materialları silir.
- Ödənişli AI API açarı lazım deyil; enerji, GPU, disk, domen və hosting xərci ola bilər.

## İnternetə yerləşdirmə
Lokal server 127.0.0.1-dədir; uzaq istifadəçi üçün avtomatik açıq deyil. Docker + Caddy nümunəsi compose.yaml, Dockerfile, Caddyfile daxilindədir. CPU inference ilə nümunə deploy:
1. .env.example faylını .env kimi kopyalayın, güclü özəl TEACHER_INVITE_CODE seçin. SUNBUL_DOMAIN=your-own-domain.example əlavə edin; həqiqi domen DNS-i serverə yönəlməlidir. 80/443 portları açıq olmalıdır.
2. docker compose up -d --build
3. docker compose exec ollama ollama pull qwen3:4b
4. docker compose exec ollama ollama pull qwen2.5vl:3b
5. docker compose logs -f app
6. Domeniniz HTTPS olduqda giriş edin. GPU əlavə konfiqurasiya tələb olunur.

Cloudflare Tunnel alternativi: yalnız tətbiq portunu tunellə açın, Ollama portunu və database-i açmayın. Domen müəyyən olduqdan sonra PUBLIC_ORIGIN=https://<sizin-domen>, SECURE_COOKIE=1 qoyub backend-i yenidən başladın. Tunnel və lokal server işlək qalmalıdır. Heç bir real domain/tunnel bu ZIP hazırlanarkən qurulmayıb.

## Test
Model olmadan HTTP/DB/media və export testi:
    python -m pip install -r backend/requirements-core.txt
    python -m unittest discover -s tests -v
Testlər müvəqqəti SQLite DB və FFmpeg ilə həqiqi 1 saniyəlik WAV istifadə edir. Post-AI testində açıq şəkildə fixture tətbiq edilir; faktiki inference əvəzi deyil. Frontend npm run build ilə yoxlanılıb. Lokal Chromium tətbiqi mövcud olmadığından brauzer render testi tamamlanmayıb.

## Sənədlər
- docs/ARCHITECTURE.md — komponentlər və data.
- docs/PRODUCTION.md — təhlükəsizlik, sınaq, backup və bazara buraxılış şərtləri.
- backend/rubric.py — BDU qaydalarının maşın oxunaqlı mənbəyi.
